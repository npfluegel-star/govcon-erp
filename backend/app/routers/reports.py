"""
Reports router — all reports return JSON and support CSV export.
"""
import csv
import io
from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models.user import User
from app.models.journal_entry import JournalEntry, JournalEntryLine, EntryStatus
from app.models.chart_of_accounts import ChartOfAccounts, CostType
from app.models.contract import Contract, ContractStatus
from app.models.timesheet import Timesheet, TimesheetStatus
from app.models.employee import Employee
from app.models.indirect_rate import IndirectRateCalculation
from app.core.auth import get_current_active_user
from typing import Optional
import uuid

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/contract-cost-summary")
async def contract_cost_summary(
    format: str = Query("json", pattern="^(json|csv)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Costs by contract, excluding unallowable accounts."""
    result = await db.execute(
        select(
            Contract.contract_number,
            Contract.contract_title,
            Contract.status,
            Contract.funded_amount,
            func.sum(JournalEntryLine.debit_amount - JournalEntryLine.credit_amount).label("incurred"),
        )
        .join(JournalEntryLine, JournalEntryLine.contract_id == Contract.id)
        .join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
        .join(ChartOfAccounts, JournalEntryLine.account_id == ChartOfAccounts.id)
        .where(
            Contract.organization_id == current_user.organization_id,
            JournalEntry.status == EntryStatus.POSTED,
            ChartOfAccounts.cost_type != CostType.UNALLOWABLE,
        )
        .group_by(
            Contract.contract_number, Contract.contract_title,
            Contract.status, Contract.funded_amount,
        )
        .order_by(Contract.contract_number)
    )
    rows = result.all()
    data = [
        {
            "contract_number": r.contract_number,
            "contract_title": r.contract_title,
            "status": r.status,
            "funded_amount": float(r.funded_amount or 0),
            "total_incurred": float(r.incurred or 0),
            "remaining": float((r.funded_amount or Decimal("0")) - (r.incurred or Decimal("0"))),
        }
        for r in rows
    ]

    if format == "csv":
        return _to_csv(data, "contract_cost_summary.csv")
    return data


@router.get("/indirect-rate-schedule")
async def indirect_rate_schedule(
    format: str = Query("json", pattern="^(json|csv)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(IndirectRateCalculation)
        .where(IndirectRateCalculation.organization_id == current_user.organization_id)
        .order_by(IndirectRateCalculation.calculated_at.desc())
    )
    calcs = result.scalars().all()
    data = [
        {
            "pool_id": str(c.indirect_rate_pool_id),
            "period_id": str(c.accounting_period_id),
            "rate_type": c.rate_type,
            "total_pool_costs": float(c.total_pool_costs),
            "allocation_base": float(c.total_allocation_base),
            "calculated_rate": float(c.calculated_rate),
            "rate_pct": f"{float(c.calculated_rate) * 100:.2f}%",
            "calculated_at": c.calculated_at.isoformat(),
        }
        for c in calcs
    ]
    if format == "csv":
        return _to_csv(data, "indirect_rate_schedule.csv")
    return data


@router.get("/unallowable-cost-register")
async def unallowable_cost_register(
    format: str = Query("json", pattern="^(json|csv)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """All costs posted to unallowable accounts — this report shows what's excluded from billing."""
    result = await db.execute(
        select(
            ChartOfAccounts.account_number,
            ChartOfAccounts.account_name,
            JournalEntryLine.description,
            JournalEntryLine.debit_amount,
            JournalEntryLine.credit_amount,
            JournalEntry.entry_date,
            JournalEntry.entry_number,
        )
        .join(JournalEntryLine, JournalEntryLine.account_id == ChartOfAccounts.id)
        .join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
        .where(
            ChartOfAccounts.organization_id == current_user.organization_id,
            ChartOfAccounts.cost_type == CostType.UNALLOWABLE,
            JournalEntry.status == EntryStatus.POSTED,
        )
        .order_by(JournalEntry.entry_date.desc())
    )
    rows = result.all()
    data = [
        {
            "entry_number": r.entry_number,
            "entry_date": str(r.entry_date),
            "account_number": r.account_number,
            "account_name": r.account_name,
            "description": r.description,
            "amount": float((r.debit_amount or 0) - (r.credit_amount or 0)),
        }
        for r in rows
    ]
    if format == "csv":
        return _to_csv(data, "unallowable_cost_register.csv")
    return data


@router.get("/precontract-costs")
async def precontract_costs(
    format: str = Query("json", pattern="^(json|csv)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Costs flagged as pre-contract — separate from active contract reporting."""
    result = await db.execute(
        select(
            Contract.contract_number,
            Contract.contract_title,
            Contract.status,
            func.sum(JournalEntryLine.debit_amount - JournalEntryLine.credit_amount).label("pre_contract_total"),
        )
        .join(JournalEntryLine, JournalEntryLine.contract_id == Contract.id)
        .join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
        .where(
            Contract.organization_id == current_user.organization_id,
            JournalEntryLine.is_precontract == True,
            JournalEntry.status == EntryStatus.POSTED,
        )
        .group_by(Contract.contract_number, Contract.contract_title, Contract.status)
        .order_by(Contract.contract_number)
    )
    rows = result.all()
    data = [
        {
            "contract_number": r.contract_number,
            "contract_title": r.contract_title,
            "contract_status": r.status,
            "pre_contract_total": float(r.pre_contract_total or 0),
        }
        for r in rows
    ]
    if format == "csv":
        return _to_csv(data, "precontract_costs.csv")
    return data


@router.get("/trial-balance")
async def trial_balance_report(
    period_id: uuid.UUID = Query(...),
    format: str = Query("json", pattern="^(json|csv)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(
            ChartOfAccounts.account_number,
            ChartOfAccounts.account_name,
            ChartOfAccounts.account_type,
            ChartOfAccounts.cost_type,
            func.sum(JournalEntryLine.debit_amount).label("total_debits"),
            func.sum(JournalEntryLine.credit_amount).label("total_credits"),
        )
        .join(JournalEntryLine, JournalEntryLine.account_id == ChartOfAccounts.id)
        .join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
        .where(
            JournalEntry.organization_id == current_user.organization_id,
            JournalEntry.accounting_period_id == period_id,
            JournalEntry.status == EntryStatus.POSTED,
        )
        .group_by(
            ChartOfAccounts.account_number, ChartOfAccounts.account_name,
            ChartOfAccounts.account_type, ChartOfAccounts.cost_type,
        )
        .order_by(ChartOfAccounts.account_number)
    )
    rows = result.all()
    data = [
        {
            "account_number": r.account_number,
            "account_name": r.account_name,
            "account_type": r.account_type,
            "cost_type": r.cost_type,
            "total_debits": float(r.total_debits or 0),
            "total_credits": float(r.total_credits or 0),
            "balance": float((r.total_debits or 0) - (r.total_credits or 0)),
        }
        for r in rows
    ]
    if format == "csv":
        return _to_csv(data, "trial_balance.csv")
    return data


@router.get("/timesheet-compliance")
async def timesheet_compliance_report(
    format: str = Query("json", pattern="^(json|csv)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Percentage of employees current on timesheets, missing timesheets."""
    emp_result = await db.execute(
        select(Employee).where(
            Employee.organization_id == current_user.organization_id,
            Employee.is_active == True,
        )
    )
    employees = emp_result.scalars().all()
    total = len(employees)

    current_week_start = date.today()
    current_week_start = current_week_start.replace(
        day=current_week_start.day - current_week_start.weekday()
    )

    certified_count = 0
    submitted_count = 0
    missing_count = 0
    emp_status = []

    for emp in employees:
        ts_result = await db.execute(
            select(Timesheet).where(
                Timesheet.employee_id == emp.id,
                Timesheet.week_start_date == current_week_start,
            )
        )
        ts = ts_result.scalar_one_or_none()
        status = ts.status if ts else "MISSING"

        if status == TimesheetStatus.CERTIFIED:
            certified_count += 1
        elif status in (TimesheetStatus.SUBMITTED, TimesheetStatus.APPROVED):
            submitted_count += 1
        else:
            missing_count += 1

        emp_status.append({
            "employee_number": emp.employee_number,
            "name": f"{emp.first_name} {emp.last_name}",
            "timesheet_status": status,
            "week_start": str(current_week_start),
        })

    data = {
        "week_start": str(current_week_start),
        "total_employees": total,
        "certified": certified_count,
        "submitted_or_approved": submitted_count,
        "missing_or_draft": missing_count,
        "compliance_rate_pct": round(certified_count / total * 100, 1) if total > 0 else 0,
        "detail": emp_status,
    }

    if format == "csv":
        return _to_csv(emp_status, "timesheet_compliance.csv")
    return data


def _to_csv(data: list, filename: str) -> StreamingResponse:
    if not data:
        return StreamingResponse(io.StringIO("No data"), media_type="text/csv")

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(data[0].keys()))
    writer.writeheader()
    writer.writerows(data)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
