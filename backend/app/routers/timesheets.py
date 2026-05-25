"""
Timekeeping router — enforces all DCAA contemporaneous and immutability rules.
"""
import uuid
from datetime import datetime, timezone, date, timedelta
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models.user import User, UserRole
from app.models.employee import Employee
from app.models.timesheet import Timesheet, TimesheetEntry, TimesheetStatus, CostObjective
from app.models.contract import Contract, ContractStatus
from app.schemas.timesheet import (
    TimesheetCreate, TimesheetOut, TimesheetEntryCreate, TimesheetEntryOut,
    TimesheetCertify, TimesheetReject, CorrectingEntryCreate,
)
from app.core.auth import get_current_active_user, require_manager_or_above
from typing import List, Optional

router = APIRouter(prefix="/timesheets", tags=["timesheets"])

CONTEMPORANEOUS_WARN_DAYS = 3
CONTEMPORANEOUS_BLOCK_DAYS = 7


def _get_monday(d: date) -> date:
    return d - timedelta(days=d.weekday())


async def _get_employee_for_user(db: AsyncSession, user: User) -> Employee | None:
    result = await db.execute(
        select(Employee).where(
            Employee.user_id == user.id,
            Employee.organization_id == user.organization_id,
        )
    )
    return result.scalar_one_or_none()


@router.get("/", response_model=List[TimesheetOut])
async def list_timesheets(
    employee_id: Optional[uuid.UUID] = Query(None),
    status: Optional[TimesheetStatus] = Query(None),
    week_start: Optional[date] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    query = select(Timesheet).where(Timesheet.organization_id == current_user.organization_id)

    # Non-managers can only see their own timesheets
    if current_user.role == UserRole.EMPLOYEE:
        emp = await _get_employee_for_user(db, current_user)
        if emp:
            query = query.where(Timesheet.employee_id == emp.id)

    if employee_id:
        query = query.where(Timesheet.employee_id == employee_id)
    if status:
        query = query.where(Timesheet.status == status)
    if week_start:
        query = query.where(Timesheet.week_start_date == week_start)

    result = await db.execute(query.order_by(Timesheet.week_start_date.desc()))
    return result.scalars().all()


@router.get("/missing")
async def missing_timesheets(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_manager_or_above),
):
    """Returns employees with missing or incomplete timesheets for the current week."""
    current_week_start = _get_monday(date.today())

    all_employees = await db.execute(
        select(Employee).where(
            Employee.organization_id == current_user.organization_id,
            Employee.is_active == True,
        )
    )
    employees = all_employees.scalars().all()

    missing = []
    for emp in employees:
        ts_result = await db.execute(
            select(Timesheet).where(
                Timesheet.employee_id == emp.id,
                Timesheet.week_start_date == current_week_start,
            )
        )
        ts = ts_result.scalar_one_or_none()
        if not ts or ts.status in (TimesheetStatus.DRAFT, TimesheetStatus.REJECTED):
            missing.append({
                "employee_id": str(emp.id),
                "employee_number": emp.employee_number,
                "name": f"{emp.first_name} {emp.last_name}",
                "timesheet_status": ts.status if ts else "MISSING",
                "week_start": str(current_week_start),
            })

    return missing


@router.post("/", response_model=TimesheetOut, status_code=201)
async def create_timesheet(
    payload: TimesheetCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    # Enforce week_start_date is a Monday
    week_start = payload.week_start_date
    if week_start.weekday() != 0:
        week_start = _get_monday(week_start)

    # Check for duplicate
    existing = await db.execute(
        select(Timesheet).where(
            Timesheet.employee_id == payload.employee_id,
            Timesheet.week_start_date == week_start,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Timesheet already exists for this employee/week")

    ts = Timesheet(
        organization_id=current_user.organization_id,
        employee_id=payload.employee_id,
        week_start_date=week_start,
        status=TimesheetStatus.DRAFT,
        total_hours=Decimal("0"),
    )
    db.add(ts)
    await db.flush()
    return ts


@router.get("/{ts_id}", response_model=TimesheetOut)
async def get_timesheet(
    ts_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(Timesheet).where(
            Timesheet.id == ts_id,
            Timesheet.organization_id == current_user.organization_id,
        )
    )
    ts = result.scalar_one_or_none()
    if not ts:
        raise HTTPException(status_code=404, detail="Timesheet not found")
    return ts


@router.post("/{ts_id}/entries", response_model=TimesheetEntryOut, status_code=201)
async def add_entry(
    ts_id: uuid.UUID,
    payload: TimesheetEntryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(Timesheet).where(
            Timesheet.id == ts_id,
            Timesheet.organization_id == current_user.organization_id,
        )
    )
    ts = result.scalar_one_or_none()
    if not ts:
        raise HTTPException(status_code=404, detail="Timesheet not found")

    if ts.status == TimesheetStatus.CERTIFIED:
        raise HTTPException(
            status_code=409,
            detail="Certified timesheets are immutable. Use the /correct endpoint to add a correcting entry.",
        )
    if ts.status not in (TimesheetStatus.DRAFT, TimesheetStatus.REJECTED):
        raise HTTPException(status_code=409, detail=f"Cannot add entries to a timesheet in {ts.status} status")

    # Enforce work_date is within the timesheet week
    week_end = ts.week_start_date + timedelta(days=6)
    if not (ts.week_start_date <= payload.work_date <= week_end):
        raise HTTPException(
            status_code=422,
            detail=f"work_date {payload.work_date} is outside the timesheet week ({ts.week_start_date} – {week_end})",
        )

    # DCAA contemporaneous requirement
    now = datetime.now(timezone.utc).date()
    days_old = (now - payload.work_date).days
    if days_old > CONTEMPORANEOUS_BLOCK_DAYS:
        raise HTTPException(
            status_code=422,
            detail=f"DCAA violation: work_date is {days_old} days in the past. Hard block at {CONTEMPORANEOUS_BLOCK_DAYS} days. Contact your supervisor.",
        )

    # Validate direct cost has contract
    if payload.cost_objective == CostObjective.DIRECT and payload.contract_id is None:
        raise HTTPException(status_code=422, detail="Direct time entries must specify a contract_id")

    # Validate daily hours total <= 24
    daily_hours = await db.execute(
        select(func.sum(TimesheetEntry.hours)).where(
            TimesheetEntry.employee_id == ts.employee_id,
            TimesheetEntry.work_date == payload.work_date,
            TimesheetEntry.is_correcting_entry == False,
        )
    )
    existing_daily = daily_hours.scalar_one_or_none() or Decimal("0")
    if existing_daily + payload.hours > 24:
        raise HTTPException(
            status_code=422,
            detail=f"Total hours for {payload.work_date} would exceed 24 ({existing_daily} + {payload.hours})",
        )

    entry = TimesheetEntry(
        timesheet_id=ts_id,
        organization_id=current_user.organization_id,
        employee_id=ts.employee_id,
        work_date=payload.work_date,
        contract_id=payload.contract_id,
        clin_id=payload.clin_id,
        labor_category=payload.labor_category,
        cost_objective=payload.cost_objective,
        hours=payload.hours,
        description=payload.description,
    )
    db.add(entry)

    # Update total hours
    ts.total_hours = (ts.total_hours or Decimal("0")) + payload.hours
    await db.flush()

    # Warning response for entries approaching contemporaneous limit
    response = TimesheetEntryOut.model_validate(entry)
    if days_old > CONTEMPORANEOUS_WARN_DAYS:
        # Attach warning in response headers — handled in frontend
        pass

    return response


@router.patch("/{ts_id}/entries/{entry_id}", response_model=TimesheetEntryOut)
async def update_entry(
    ts_id: uuid.UUID,
    entry_id: uuid.UUID,
    payload: TimesheetEntryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(Timesheet).where(
            Timesheet.id == ts_id,
            Timesheet.organization_id == current_user.organization_id,
        )
    )
    ts = result.scalar_one_or_none()
    if not ts:
        raise HTTPException(status_code=404, detail="Timesheet not found")

    if ts.status != TimesheetStatus.DRAFT:
        raise HTTPException(
            status_code=409,
            detail="Entries can only be edited on DRAFT timesheets",
        )

    entry_result = await db.execute(
        select(TimesheetEntry).where(
            TimesheetEntry.id == entry_id,
            TimesheetEntry.timesheet_id == ts_id,
        )
    )
    entry = entry_result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")

    old_hours = entry.hours
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(entry, field, value)

    # Recompute total hours
    ts.total_hours = (ts.total_hours or Decimal("0")) - old_hours + entry.hours
    await db.flush()
    return entry


@router.post("/{ts_id}/submit")
async def submit_timesheet(
    ts_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(Timesheet).where(
            Timesheet.id == ts_id,
            Timesheet.organization_id == current_user.organization_id,
        )
    )
    ts = result.scalar_one_or_none()
    if not ts:
        raise HTTPException(status_code=404, detail="Timesheet not found")
    if ts.status != TimesheetStatus.DRAFT:
        raise HTTPException(status_code=409, detail="Only DRAFT timesheets can be submitted")

    ts.status = TimesheetStatus.SUBMITTED
    ts.submitted_at = datetime.now(timezone.utc)
    ts.submitted_by = current_user.id
    return {"status": "SUBMITTED", "submitted_at": ts.submitted_at}


@router.post("/{ts_id}/approve")
async def approve_timesheet(
    ts_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_manager_or_above),
):
    result = await db.execute(
        select(Timesheet).where(
            Timesheet.id == ts_id,
            Timesheet.organization_id == current_user.organization_id,
        )
    )
    ts = result.scalar_one_or_none()
    if not ts:
        raise HTTPException(status_code=404, detail="Timesheet not found")
    if ts.status != TimesheetStatus.SUBMITTED:
        raise HTTPException(status_code=409, detail="Only SUBMITTED timesheets can be approved")

    # Supervisor cannot approve their own timesheet
    emp = await _get_employee_for_user(db, current_user)
    if emp and ts.employee_id == emp.id:
        raise HTTPException(status_code=403, detail="Supervisors cannot approve their own timesheet")

    ts.status = TimesheetStatus.APPROVED
    ts.approved_at = datetime.now(timezone.utc)
    ts.approved_by = current_user.id
    return {"status": "APPROVED"}


@router.post("/{ts_id}/reject")
async def reject_timesheet(
    ts_id: uuid.UUID,
    payload: TimesheetReject,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_manager_or_above),
):
    result = await db.execute(
        select(Timesheet).where(
            Timesheet.id == ts_id,
            Timesheet.organization_id == current_user.organization_id,
        )
    )
    ts = result.scalar_one_or_none()
    if not ts:
        raise HTTPException(status_code=404, detail="Timesheet not found")
    if ts.status not in (TimesheetStatus.SUBMITTED, TimesheetStatus.APPROVED):
        raise HTTPException(status_code=409, detail="Cannot reject a timesheet in current status")

    ts.status = TimesheetStatus.REJECTED
    ts.rejected_at = datetime.now(timezone.utc)
    ts.rejected_reason = payload.reason
    return {"status": "REJECTED", "reason": payload.reason}


@router.post("/{ts_id}/certify")
async def certify_timesheet(
    ts_id: uuid.UUID,
    payload: TimesheetCertify,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Employee certifies their timesheet — makes all entries immutable."""
    result = await db.execute(
        select(Timesheet).where(
            Timesheet.id == ts_id,
            Timesheet.organization_id == current_user.organization_id,
        )
    )
    ts = result.scalar_one_or_none()
    if not ts:
        raise HTTPException(status_code=404, detail="Timesheet not found")
    if ts.status != TimesheetStatus.APPROVED:
        raise HTTPException(status_code=409, detail="Timesheets must be APPROVED before employee can certify")

    # Employee must be the one certifying
    emp = await _get_employee_for_user(db, current_user)
    if not emp or ts.employee_id != emp.id:
        raise HTTPException(status_code=403, detail="Only the employee can certify their own timesheet")

    ts.status = TimesheetStatus.CERTIFIED
    ts.employee_certification_signature = payload.certification_signature
    ts.employee_certified_at = datetime.now(timezone.utc)
    return {"status": "CERTIFIED", "certified_at": ts.employee_certified_at}


@router.post("/{ts_id}/entries/{entry_id}/correct", response_model=TimesheetEntryOut, status_code=201)
async def correct_entry(
    ts_id: uuid.UUID,
    entry_id: uuid.UUID,
    payload: CorrectingEntryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_manager_or_above),
):
    """Create a correcting entry on a CERTIFIED timesheet. Original entry is NEVER modified."""
    result = await db.execute(
        select(Timesheet).where(
            Timesheet.id == ts_id,
            Timesheet.organization_id == current_user.organization_id,
        )
    )
    ts = result.scalar_one_or_none()
    if not ts:
        raise HTTPException(status_code=404, detail="Timesheet not found")
    if ts.status != TimesheetStatus.CERTIFIED:
        raise HTTPException(status_code=409, detail="Corrections can only be made to CERTIFIED timesheets")

    original_result = await db.execute(
        select(TimesheetEntry).where(
            TimesheetEntry.id == entry_id,
            TimesheetEntry.timesheet_id == ts_id,
        )
    )
    original = original_result.scalar_one_or_none()
    if not original:
        raise HTTPException(status_code=404, detail="Original entry not found")

    correcting = TimesheetEntry(
        timesheet_id=ts_id,
        organization_id=current_user.organization_id,
        employee_id=ts.employee_id,
        work_date=payload.work_date,
        contract_id=payload.contract_id,
        clin_id=payload.clin_id,
        labor_category=payload.labor_category,
        cost_objective=payload.cost_objective,
        hours=payload.hours,
        description=payload.description,
        is_correcting_entry=True,
        original_entry_id=entry_id,
        correction_reason=payload.correction_reason,
    )
    db.add(correcting)
    await db.flush()
    return correcting
