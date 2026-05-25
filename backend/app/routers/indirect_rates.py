import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.indirect_rate import IndirectRatePool, IndirectRateCalculation, RateType
from app.models.accounting_period import AccountingPeriod
from app.schemas.indirect_rate import PoolCreate, PoolUpdate, PoolOut, RateCalculationOut, RateCalculationRequest
from app.core.auth import get_current_active_user, require_admin_or_controller
from app.core.indirect_rates import run_rate_calculation
from typing import List, Optional

router = APIRouter(prefix="/indirect-rates", tags=["indirect-rates"])


@router.get("/pools", response_model=List[PoolOut])
async def list_pools(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(IndirectRatePool).where(IndirectRatePool.organization_id == current_user.organization_id)
    )
    return result.scalars().all()


@router.post("/pools", response_model=PoolOut, status_code=201)
async def create_pool(
    payload: PoolCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    pool = IndirectRatePool(**payload.model_dump(), organization_id=current_user.organization_id)
    db.add(pool)
    await db.flush()
    return pool


@router.patch("/pools/{pool_id}", response_model=PoolOut)
async def update_pool(
    pool_id: uuid.UUID,
    payload: PoolUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    result = await db.execute(
        select(IndirectRatePool).where(
            IndirectRatePool.id == pool_id,
            IndirectRatePool.organization_id == current_user.organization_id,
        )
    )
    pool = result.scalar_one_or_none()
    if not pool:
        raise HTTPException(status_code=404, detail="Pool not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(pool, field, value)
    return pool


@router.post("/calculate", response_model=RateCalculationOut)
async def calculate_rates(
    payload: RateCalculationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    pool_result = await db.execute(
        select(IndirectRatePool).where(
            IndirectRatePool.id == payload.pool_id,
            IndirectRatePool.organization_id == current_user.organization_id,
        )
    )
    pool = pool_result.scalar_one_or_none()
    if not pool:
        raise HTTPException(status_code=404, detail="Pool not found")

    period_result = await db.execute(
        select(AccountingPeriod).where(
            AccountingPeriod.id == payload.period_id,
            AccountingPeriod.organization_id == current_user.organization_id,
        )
    )
    period = period_result.scalar_one_or_none()
    if not period:
        raise HTTPException(status_code=404, detail="Accounting period not found")

    calc = await run_rate_calculation(
        db, current_user.organization_id, pool, period,
        payload.rate_type, current_user.id,
    )
    return calc


@router.get("/history", response_model=List[RateCalculationOut])
async def rate_history(
    pool_id: Optional[uuid.UUID] = Query(None),
    fiscal_year: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    query = select(IndirectRateCalculation).where(
        IndirectRateCalculation.organization_id == current_user.organization_id
    )
    if pool_id:
        query = query.where(IndirectRateCalculation.indirect_rate_pool_id == pool_id)
    if fiscal_year:
        query = (
            query.join(AccountingPeriod, IndirectRateCalculation.accounting_period_id == AccountingPeriod.id)
            .where(AccountingPeriod.fiscal_year == fiscal_year)
        )
    result = await db.execute(query.order_by(IndirectRateCalculation.calculated_at.desc()))
    return result.scalars().all()


@router.get("/forward-pricing-schedule")
async def forward_pricing_schedule(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Return most recent FORWARD_PRICING or PROVISIONAL rate per pool for bid purposes."""
    result = await db.execute(
        select(IndirectRatePool).where(
            IndirectRatePool.organization_id == current_user.organization_id,
            IndirectRatePool.is_active == True,
        )
    )
    pools = result.scalars().all()

    schedule = []
    for pool in pools:
        rate_result = await db.execute(
            select(IndirectRateCalculation)
            .where(
                IndirectRateCalculation.indirect_rate_pool_id == pool.id,
                IndirectRateCalculation.rate_type.in_([RateType.FORWARD_PRICING, RateType.PROVISIONAL]),
            )
            .order_by(IndirectRateCalculation.calculated_at.desc())
            .limit(1)
        )
        latest_rate = rate_result.scalar_one_or_none()
        schedule.append({
            "pool_id": str(pool.id),
            "pool_name": pool.pool_name,
            "pool_type": pool.pool_type,
            "fiscal_year": pool.fiscal_year,
            "allocation_base": pool.allocation_base,
            "rate": float(latest_rate.calculated_rate) if latest_rate else None,
            "rate_type": latest_rate.rate_type if latest_rate else None,
            "as_of": latest_rate.calculated_at.isoformat() if latest_rate else None,
        })

    return {"forward_pricing_schedule": schedule}
