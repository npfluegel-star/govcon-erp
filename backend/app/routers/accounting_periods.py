import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone
from app.database import get_db
from app.models.user import User, UserRole
from app.models.accounting_period import AccountingPeriod, PeriodStatus
from app.schemas.accounting_period import PeriodCreate, PeriodUpdate, PeriodOut
from app.core.auth import get_current_active_user, require_admin_or_controller, require_admin
from typing import List

router = APIRouter(prefix="/accounting-periods", tags=["accounting-periods"])


@router.get("/", response_model=List[PeriodOut])
async def list_periods(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(AccountingPeriod)
        .where(AccountingPeriod.organization_id == current_user.organization_id)
        .order_by(AccountingPeriod.start_date.desc())
    )
    return result.scalars().all()


@router.post("/", response_model=PeriodOut, status_code=201)
async def create_period(
    payload: PeriodCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    if payload.end_date <= payload.start_date:
        raise HTTPException(status_code=422, detail="end_date must be after start_date")

    period = AccountingPeriod(
        organization_id=current_user.organization_id,
        period_name=payload.period_name,
        fiscal_year=payload.fiscal_year,
        period_number=payload.period_number,
        start_date=payload.start_date,
        end_date=payload.end_date,
        status=PeriodStatus.OPEN,
    )
    db.add(period)
    await db.flush()
    return period


@router.post("/{period_id}/close")
async def close_period(
    period_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    result = await db.execute(
        select(AccountingPeriod).where(
            AccountingPeriod.id == period_id,
            AccountingPeriod.organization_id == current_user.organization_id,
        )
    )
    period = result.scalar_one_or_none()
    if not period:
        raise HTTPException(status_code=404, detail="Period not found")
    if period.status == PeriodStatus.LOCKED:
        raise HTTPException(status_code=409, detail="Period is locked and cannot be closed again")
    if period.status == PeriodStatus.CLOSED:
        raise HTTPException(status_code=409, detail="Period is already closed")

    period.status = PeriodStatus.CLOSED
    period.closed_at = datetime.now(timezone.utc)
    period.closed_by = current_user.id
    return {"period_id": str(period_id), "status": "CLOSED"}


@router.post("/{period_id}/reopen")
async def reopen_period(
    period_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    result = await db.execute(
        select(AccountingPeriod).where(
            AccountingPeriod.id == period_id,
            AccountingPeriod.organization_id == current_user.organization_id,
        )
    )
    period = result.scalar_one_or_none()
    if not period:
        raise HTTPException(status_code=404, detail="Period not found")
    if period.status == PeriodStatus.LOCKED:
        raise HTTPException(status_code=409, detail="LOCKED periods cannot be reopened. Contact your system administrator.")
    if period.status == PeriodStatus.OPEN:
        raise HTTPException(status_code=409, detail="Period is already open")

    period.status = PeriodStatus.OPEN
    period.closed_at = None
    period.closed_by = None
    return {"period_id": str(period_id), "status": "OPEN"}
