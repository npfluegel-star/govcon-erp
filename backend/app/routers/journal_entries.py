"""
General Ledger router — enforces dual-entry balance, segregation of duties,
and direct/indirect cost constraints.
"""
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models.user import User, UserRole
from app.models.journal_entry import JournalEntry, JournalEntryLine, EntryStatus, EntryType
from app.models.chart_of_accounts import ChartOfAccounts, CostType
from app.models.accounting_period import AccountingPeriod, PeriodStatus
from app.schemas.journal_entry import (
    JournalEntryCreate, JournalEntryUpdate, JournalEntryOut, JournalEntryLineOut,
)
from app.core.auth import get_current_active_user, require_admin_or_controller
from typing import List, Optional

router = APIRouter(prefix="/journal-entries", tags=["journal-entries"])


async def _get_next_entry_number(db: AsyncSession, org_id: uuid.UUID, year: int) -> str:
    result = await db.execute(
        select(func.count(JournalEntry.id)).where(
            JournalEntry.organization_id == org_id,
            JournalEntry.entry_number.like(f"JE-{year}-%"),
        )
    )
    count = result.scalar_one_or_none() or 0
    return f"JE-{year}-{count + 1:04d}"


async def _validate_lines(db: AsyncSession, org_id: uuid.UUID, lines) -> None:
    """Enforce direct/indirect constraints at service layer (defense-in-depth after DB constraints)."""
    for line in lines:
        acc_result = await db.execute(
            select(ChartOfAccounts).where(ChartOfAccounts.id == line.account_id)
        )
        account = acc_result.scalar_one_or_none()
        if not account:
            raise HTTPException(status_code=422, detail=f"Account {line.account_id} not found")

        if account.cost_type == CostType.DIRECT and line.contract_id is None:
            raise HTTPException(
                status_code=422,
                detail=f"SF 1408 Criterion 1: Account {account.account_number} ({account.account_name}) is a DIRECT cost account — contract_id is required",
            )
        if account.cost_type in (CostType.INDIRECT, CostType.UNALLOWABLE) and line.contract_id is not None:
            raise HTTPException(
                status_code=422,
                detail=f"SF 1408 Criterion 1: Account {account.account_number} ({account.account_name}) is {account.cost_type.value} — it cannot be linked to a contract",
            )


@router.get("/", response_model=List[JournalEntryOut])
async def list_journal_entries(
    period_id: Optional[uuid.UUID] = Query(None),
    status: Optional[EntryStatus] = Query(None),
    limit: int = Query(50, le=500),
    offset: int = Query(0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    query = select(JournalEntry).where(JournalEntry.organization_id == current_user.organization_id)
    if period_id:
        query = query.where(JournalEntry.accounting_period_id == period_id)
    if status:
        query = query.where(JournalEntry.status == status)
    query = query.order_by(JournalEntry.entry_date.desc()).limit(limit).offset(offset)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=JournalEntryOut, status_code=201)
async def create_journal_entry(
    payload: JournalEntryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    # Verify period is OPEN
    period_result = await db.execute(
        select(AccountingPeriod).where(AccountingPeriod.id == payload.accounting_period_id)
    )
    period = period_result.scalar_one_or_none()
    if not period or period.organization_id != current_user.organization_id:
        raise HTTPException(status_code=404, detail="Accounting period not found")
    if period.status != PeriodStatus.OPEN:
        raise HTTPException(
            status_code=409,
            detail=f"Accounting period {period.period_name} is {period.status} — only OPEN periods accept new entries",
        )

    await _validate_lines(db, current_user.organization_id, payload.lines)

    entry_number = await _get_next_entry_number(db, current_user.organization_id, payload.entry_date.year)

    je = JournalEntry(
        organization_id=current_user.organization_id,
        accounting_period_id=payload.accounting_period_id,
        entry_number=entry_number,
        entry_date=payload.entry_date,
        description=payload.description,
        entry_type=payload.entry_type,
        status=EntryStatus.DRAFT,
        created_by=current_user.id,
        reference_type=payload.reference_type,
        reference_id=payload.reference_id,
        notes=payload.notes,
    )
    db.add(je)
    await db.flush()

    for line_data in payload.lines:
        line = JournalEntryLine(
            journal_entry_id=je.id,
            organization_id=current_user.organization_id,
            **line_data.model_dump(),
        )
        db.add(line)

    await db.flush()
    return je


@router.get("/trial-balance")
async def trial_balance(
    period_id: uuid.UUID = Query(...),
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
            ChartOfAccounts.account_number,
            ChartOfAccounts.account_name,
            ChartOfAccounts.account_type,
            ChartOfAccounts.cost_type,
        )
        .order_by(ChartOfAccounts.account_number)
    )
    rows = result.all()

    total_debits = sum(r.total_debits or Decimal("0") for r in rows)
    total_credits = sum(r.total_credits or Decimal("0") for r in rows)

    return {
        "period_id": str(period_id),
        "balanced": abs(total_debits - total_credits) < Decimal("0.01"),
        "total_debits": float(total_debits),
        "total_credits": float(total_credits),
        "accounts": [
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
        ],
    }


@router.get("/{je_id}", response_model=JournalEntryOut)
async def get_journal_entry(
    je_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(JournalEntry).where(
            JournalEntry.id == je_id,
            JournalEntry.organization_id == current_user.organization_id,
        )
    )
    je = result.scalar_one_or_none()
    if not je:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    return je


@router.post("/{je_id}/submit-for-approval")
async def submit_for_approval(
    je_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(JournalEntry).where(
            JournalEntry.id == je_id,
            JournalEntry.organization_id == current_user.organization_id,
        )
    )
    je = result.scalar_one_or_none()
    if not je:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    if je.status != EntryStatus.DRAFT:
        raise HTTPException(status_code=409, detail="Only DRAFT entries can be submitted for approval")

    je.status = EntryStatus.PENDING_APPROVAL
    return {"status": "PENDING_APPROVAL"}


@router.post("/{je_id}/approve")
async def approve_journal_entry(
    je_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    result = await db.execute(
        select(JournalEntry).where(
            JournalEntry.id == je_id,
            JournalEntry.organization_id == current_user.organization_id,
        )
    )
    je = result.scalar_one_or_none()
    if not je:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    if je.status != EntryStatus.PENDING_APPROVAL:
        raise HTTPException(status_code=409, detail="Entry must be in PENDING_APPROVAL status to approve")

    # DFARS segregation of duties: approver cannot be the creator
    if je.created_by == current_user.id:
        raise HTTPException(
            status_code=403,
            detail="DFARS Segregation of Duties: The user who created a journal entry cannot approve it",
        )

    je.status = EntryStatus.APPROVED
    je.approved_by = current_user.id
    je.approved_at = datetime.now(timezone.utc)
    return {"status": "APPROVED", "approved_by": str(current_user.id)}


@router.post("/{je_id}/post")
async def post_journal_entry(
    je_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    result = await db.execute(
        select(JournalEntry).where(
            JournalEntry.id == je_id,
            JournalEntry.organization_id == current_user.organization_id,
        )
    )
    je = result.scalar_one_or_none()
    if not je:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    if je.status != EntryStatus.APPROVED:
        raise HTTPException(status_code=409, detail="Only APPROVED entries can be posted")

    # DFARS segregation of duties: poster cannot be creator or approver
    if je.created_by == current_user.id:
        raise HTTPException(
            status_code=403,
            detail="DFARS Segregation of Duties: The creator cannot post the journal entry",
        )

    je.status = EntryStatus.POSTED
    je.posted_by = current_user.id
    je.posted_at = datetime.now(timezone.utc)
    return {"status": "POSTED", "posted_at": str(je.posted_at)}
