import uuid
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.compliance import SF1408ReadinessSnapshot
from app.models.audit_log import AuditLog
from app.models.far31 import FAR31UnallowableCode
from app.models.journal_entry import JournalEntryLine, JournalEntry, EntryStatus
from app.schemas.compliance import SF1408ReportOut, SF1408SnapshotOut, AuditLogOut
from app.core.auth import get_current_active_user, require_admin_or_controller
from app.core.compliance import run_sf1408_assessment, CriterionResult
from typing import List, Optional

router = APIRouter(prefix="/compliance", tags=["compliance"])


@router.get("/sf1408", response_model=SF1408ReportOut)
async def get_sf1408_readiness(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await run_sf1408_assessment(db, current_user.organization_id)
    return SF1408ReportOut(
        overall_score=result.overall_score,
        criteria=[
            {
                "criterion": c.criterion,
                "score": c.score,
                "passed": c.passed,
                "title": c.title,
                "findings": c.findings,
            }
            for c in result.criteria
        ],
        findings=result.findings,
    )


@router.post("/sf1408/snapshot", response_model=SF1408SnapshotOut, status_code=201)
async def save_sf1408_snapshot(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    result = await run_sf1408_assessment(db, current_user.organization_id)

    scores = {c.criterion: c.score for c in result.criteria}
    snapshot = SF1408ReadinessSnapshot(
        organization_id=current_user.organization_id,
        snapshot_date=date.today(),
        overall_score=result.overall_score,
        criterion_1_score=scores.get(1, 0),
        criterion_2_score=scores.get(2, 0),
        criterion_3_score=scores.get(3, 0),
        criterion_4_score=scores.get(4, 0),
        criterion_5_score=scores.get(5, 0),
        criterion_6_score=scores.get(6, 0),
        criterion_7_score=scores.get(7, 0),
        criterion_8_score=scores.get(8, 0),
        criterion_9_score=scores.get(9, 0),
        criterion_10_score=scores.get(10, 0),
        findings=result.findings,
    )
    db.add(snapshot)
    await db.flush()
    return snapshot


@router.get("/sf1408/history", response_model=List[SF1408SnapshotOut])
async def sf1408_history(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(SF1408ReadinessSnapshot)
        .where(SF1408ReadinessSnapshot.organization_id == current_user.organization_id)
        .order_by(SF1408ReadinessSnapshot.created_at.desc())
    )
    return result.scalars().all()


@router.get("/audit-trail", response_model=List[AuditLogOut])
async def audit_trail(
    table_name: Optional[str] = Query(None),
    changed_by: Optional[uuid.UUID] = Query(None),
    limit: int = Query(100, le=1000),
    offset: int = Query(0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    query = select(AuditLog).where(AuditLog.organization_id == current_user.organization_id)
    if table_name:
        query = query.where(AuditLog.table_name == table_name)
    if changed_by:
        query = query.where(AuditLog.changed_by == changed_by)
    query = query.order_by(AuditLog.changed_at.desc()).limit(limit).offset(offset)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/far31/codes")
async def far31_codes(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(select(FAR31UnallowableCode).order_by(FAR31UnallowableCode.far_citation))
    codes = result.scalars().all()
    return [
        {
            "id": c.id,
            "far_citation": c.far_citation,
            "category_name": c.category_name,
            "description": c.description,
            "is_always_unallowable": c.is_always_unallowable,
            "conditions": c.conditions,
            "account_number_suggestion": c.account_number_suggestion,
        }
        for c in codes
    ]


@router.get("/far31/scan-transactions")
async def scan_unallowables(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Scan recent transaction descriptions for probable unallowable cost indicators."""
    UNALLOWABLE_KEYWORDS = [
        "entertainment", "alcohol", "beer", "wine", "spirits", "cocktail", "bar tab",
        "holiday party", "team dinner", "golf", "sporting event", "concert", "show",
        "lobbying", "political", "campaign", "donation", "charity", "contribution",
        "fine", "penalty", "settlement", "interest expense", "financing fee",
        "advertising", "promotion", "PR agency", "public relations",
        "executive bonus", "relocation", "personal", "travel spouse",
    ]

    result = await db.execute(
        select(JournalEntryLine)
        .join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
        .where(
            JournalEntryLine.organization_id == current_user.organization_id,
            JournalEntry.status.in_([EntryStatus.DRAFT, EntryStatus.POSTED]),
        )
        .order_by(JournalEntry.entry_date.desc())
        .limit(500)
    )
    lines = result.scalars().all()

    flagged = []
    for line in lines:
        desc = (line.description or "").lower()
        for keyword in UNALLOWABLE_KEYWORDS:
            if keyword in desc:
                flagged.append({
                    "journal_entry_line_id": str(line.id),
                    "journal_entry_id": str(line.journal_entry_id),
                    "description": line.description,
                    "debit_amount": float(line.debit_amount),
                    "credit_amount": float(line.credit_amount),
                    "matched_keyword": keyword,
                })
                break

    return {"flagged_count": len(flagged), "flagged_transactions": flagged}
