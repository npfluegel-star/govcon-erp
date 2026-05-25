import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models.user import User
from app.models.chart_of_accounts import ChartOfAccounts, CostType, AccountType, IndirectPool
from app.models.journal_entry import JournalEntryLine, JournalEntry, EntryStatus
from app.schemas.chart_of_accounts import AccountCreate, AccountUpdate, AccountOut
from app.core.auth import get_current_active_user, require_admin_or_controller
from typing import List, Optional

router = APIRouter(prefix="/accounts", tags=["chart-of-accounts"])


@router.get("/", response_model=List[AccountOut])
async def list_accounts(
    cost_type: Optional[CostType] = Query(None),
    account_type: Optional[AccountType] = Query(None),
    indirect_pool: Optional[IndirectPool] = Query(None),
    active_only: bool = Query(True),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    query = select(ChartOfAccounts).where(
        ChartOfAccounts.organization_id == current_user.organization_id
    )
    if cost_type:
        query = query.where(ChartOfAccounts.cost_type == cost_type)
    if account_type:
        query = query.where(ChartOfAccounts.account_type == account_type)
    if indirect_pool:
        query = query.where(ChartOfAccounts.indirect_pool_assignment == indirect_pool)
    if active_only:
        query = query.where(ChartOfAccounts.is_active == True)

    query = query.order_by(ChartOfAccounts.account_number)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/summary")
async def accounts_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Balance by account with direct/indirect breakdown."""
    result = await db.execute(
        select(
            ChartOfAccounts.id,
            ChartOfAccounts.account_number,
            ChartOfAccounts.account_name,
            ChartOfAccounts.cost_type,
            func.sum(JournalEntryLine.debit_amount - JournalEntryLine.credit_amount).label("balance"),
        )
        .outerjoin(JournalEntryLine, JournalEntryLine.account_id == ChartOfAccounts.id)
        .outerjoin(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
        .where(
            ChartOfAccounts.organization_id == current_user.organization_id,
            ChartOfAccounts.is_active == True,
        )
        .group_by(
            ChartOfAccounts.id,
            ChartOfAccounts.account_number,
            ChartOfAccounts.account_name,
            ChartOfAccounts.cost_type,
        )
        .order_by(ChartOfAccounts.account_number)
    )
    rows = result.all()
    return [
        {
            "account_id": str(r.id),
            "account_number": r.account_number,
            "account_name": r.account_name,
            "cost_type": r.cost_type,
            "balance": float(r.balance or 0),
        }
        for r in rows
    ]


@router.post("/", response_model=AccountOut, status_code=201)
async def create_account(
    payload: AccountCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    # Validate indirect pool assignment
    if payload.cost_type == CostType.INDIRECT and payload.indirect_pool_assignment is None:
        raise HTTPException(
            status_code=422,
            detail="Indirect accounts must have an indirect_pool_assignment (FRINGE, OVERHEAD, or GA)",
        )
    if payload.cost_type != CostType.INDIRECT and payload.indirect_pool_assignment is not None:
        raise HTTPException(
            status_code=422,
            detail="Only INDIRECT accounts may have an indirect_pool_assignment",
        )

    account = ChartOfAccounts(
        **payload.model_dump(),
        organization_id=current_user.organization_id,
    )
    db.add(account)
    await db.flush()
    return account


@router.get("/{account_id}", response_model=AccountOut)
async def get_account(
    account_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(ChartOfAccounts).where(
            ChartOfAccounts.id == account_id,
            ChartOfAccounts.organization_id == current_user.organization_id,
        )
    )
    acc = result.scalar_one_or_none()
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    return acc


@router.patch("/{account_id}", response_model=AccountOut)
async def update_account(
    account_id: uuid.UUID,
    payload: AccountUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    result = await db.execute(
        select(ChartOfAccounts).where(
            ChartOfAccounts.id == account_id,
            ChartOfAccounts.organization_id == current_user.organization_id,
        )
    )
    acc = result.scalar_one_or_none()
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(acc, field, value)
    return acc
