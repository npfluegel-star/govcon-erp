import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from decimal import Decimal
from app.database import get_db
from app.models.user import User, UserRole
from app.models.contract import Contract, ContractStatus
from app.models.contract_clin import ContractCLIN
from app.models.journal_entry import JournalEntryLine, JournalEntry, EntryStatus
from app.models.chart_of_accounts import ChartOfAccounts, CostType
from app.schemas.contract import ContractCreate, ContractUpdate, ContractOut
from app.schemas.contract_clin import CLINCreate, CLINUpdate, CLINOut
from app.core.auth import get_current_active_user, require_admin_or_controller, require_manager_or_above
from typing import List, Optional

router = APIRouter(prefix="/contracts", tags=["contracts"])


@router.get("/", response_model=List[ContractOut])
async def list_contracts(
    status: Optional[ContractStatus] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    query = select(Contract).where(Contract.organization_id == current_user.organization_id)
    if status:
        query = query.where(Contract.status == status)
    result = await db.execute(query.order_by(Contract.contract_number))
    return result.scalars().all()


@router.post("/", response_model=ContractOut, status_code=201)
async def create_contract(
    payload: ContractCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_manager_or_above),
):
    contract = Contract(**payload.model_dump(), organization_id=current_user.organization_id)
    db.add(contract)
    await db.flush()
    return contract


@router.get("/{contract_id}", response_model=ContractOut)
async def get_contract(
    contract_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(Contract).where(
            Contract.id == contract_id,
            Contract.organization_id == current_user.organization_id,
        )
    )
    contract = result.scalar_one_or_none()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    return contract


@router.patch("/{contract_id}", response_model=ContractOut)
async def update_contract(
    contract_id: uuid.UUID,
    payload: ContractUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_manager_or_above),
):
    result = await db.execute(
        select(Contract).where(
            Contract.id == contract_id,
            Contract.organization_id == current_user.organization_id,
        )
    )
    contract = result.scalar_one_or_none()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(contract, field, value)
    return contract


@router.delete("/{contract_id}", status_code=204)
async def delete_contract(
    contract_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    result = await db.execute(
        select(Contract).where(
            Contract.id == contract_id,
            Contract.organization_id == current_user.organization_id,
        )
    )
    contract = result.scalar_one_or_none()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    if contract.status == ContractStatus.ACTIVE:
        raise HTTPException(status_code=409, detail="Cannot delete an ACTIVE contract")
    await db.delete(contract)


@router.get("/{contract_id}/cost-summary")
async def contract_cost_summary(
    contract_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(Contract).where(
            Contract.id == contract_id,
            Contract.organization_id == current_user.organization_id,
        )
    )
    contract = result.scalar_one_or_none()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    costs = await db.execute(
        select(
            ChartOfAccounts.account_number,
            ChartOfAccounts.account_name,
            func.sum(JournalEntryLine.debit_amount - JournalEntryLine.credit_amount).label("amount"),
        )
        .join(JournalEntryLine, JournalEntryLine.account_id == ChartOfAccounts.id)
        .join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
        .where(
            JournalEntryLine.contract_id == contract_id,
            JournalEntry.status == EntryStatus.POSTED,
            ChartOfAccounts.cost_type != CostType.UNALLOWABLE,
        )
        .group_by(ChartOfAccounts.account_number, ChartOfAccounts.account_name)
        .order_by(ChartOfAccounts.account_number)
    )
    cost_rows = costs.all()

    total_incurred = sum(r.amount or Decimal("0") for r in cost_rows)
    return {
        "contract_id": str(contract_id),
        "contract_number": contract.contract_number,
        "funded_amount": float(contract.funded_amount or 0),
        "total_incurred": float(total_incurred),
        "remaining": float((contract.funded_amount or Decimal("0")) - total_incurred),
        "by_account": [
            {
                "account_number": r.account_number,
                "account_name": r.account_name,
                "amount": float(r.amount or 0),
            }
            for r in cost_rows
        ],
    }


@router.get("/{contract_id}/burn-rate")
async def contract_burn_rate(
    contract_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(Contract).where(
            Contract.id == contract_id,
            Contract.organization_id == current_user.organization_id,
        )
    )
    contract = result.scalar_one_or_none()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    costs_result = await db.execute(
        select(func.sum(JournalEntryLine.debit_amount - JournalEntryLine.credit_amount))
        .join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
        .where(
            JournalEntryLine.contract_id == contract_id,
            JournalEntry.status == EntryStatus.POSTED,
        )
    )
    total_incurred = costs_result.scalar_one_or_none() or Decimal("0")
    funded = contract.funded_amount or Decimal("0")
    ceiling = contract.ceiling_amount or Decimal("0")

    burn_pct = float(total_incurred / funded * 100) if funded > 0 else 0

    return {
        "contract_id": str(contract_id),
        "funded_amount": float(funded),
        "ceiling_amount": float(ceiling),
        "total_incurred": float(total_incurred),
        "burn_percentage": round(burn_pct, 2),
        "remaining_funded": float(funded - total_incurred),
    }


@router.post("/{contract_id}/activate")
async def activate_contract(
    contract_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    """Transition PRE_CONTRACT → ACTIVE and flag pre-contract cost transfer workflow."""
    result = await db.execute(
        select(Contract).where(
            Contract.id == contract_id,
            Contract.organization_id == current_user.organization_id,
        )
    )
    contract = result.scalar_one_or_none()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    if contract.status != ContractStatus.PRE_CONTRACT:
        raise HTTPException(status_code=409, detail="Only PRE_CONTRACT contracts can be activated")

    contract.status = ContractStatus.ACTIVE

    # Count pre-contract costs that will need transfer
    pre_costs = await db.execute(
        select(func.sum(JournalEntryLine.debit_amount - JournalEntryLine.credit_amount))
        .join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
        .where(
            JournalEntryLine.contract_id == contract_id,
            JournalEntryLine.is_precontract == True,
            JournalEntry.status == EntryStatus.POSTED,
        )
    )
    pre_cost_total = pre_costs.scalar_one_or_none() or Decimal("0")

    return {
        "contract_id": str(contract_id),
        "status": "ACTIVE",
        "pre_contract_costs_to_transfer": float(pre_cost_total),
        "message": "Contract activated. Pre-contract costs must be reviewed and transferred via a journal entry.",
    }


# ── CLIN routes ──────────────────────────────────────────────────────────────

@router.get("/{contract_id}/clins", response_model=List[CLINOut])
async def list_clins(
    contract_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(ContractCLIN).where(
            ContractCLIN.contract_id == contract_id,
            ContractCLIN.organization_id == current_user.organization_id,
        )
    )
    return result.scalars().all()


@router.post("/{contract_id}/clins", response_model=CLINOut, status_code=201)
async def create_clin(
    contract_id: uuid.UUID,
    payload: CLINCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_manager_or_above),
):
    result = await db.execute(
        select(Contract).where(
            Contract.id == contract_id,
            Contract.organization_id == current_user.organization_id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Contract not found")

    clin = ContractCLIN(
        **payload.model_dump(),
        contract_id=contract_id,
        organization_id=current_user.organization_id,
    )
    db.add(clin)
    await db.flush()
    return clin


@router.patch("/{contract_id}/clins/{clin_id}", response_model=CLINOut)
async def update_clin(
    contract_id: uuid.UUID,
    clin_id: uuid.UUID,
    payload: CLINUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_manager_or_above),
):
    result = await db.execute(
        select(ContractCLIN).where(
            ContractCLIN.id == clin_id,
            ContractCLIN.contract_id == contract_id,
            ContractCLIN.organization_id == current_user.organization_id,
        )
    )
    clin = result.scalar_one_or_none()
    if not clin:
        raise HTTPException(status_code=404, detail="CLIN not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(clin, field, value)
    return clin
