import uuid
from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel
from typing import List, Optional, Any


class CriterionOut(BaseModel):
    criterion: int
    score: float
    passed: bool
    title: str
    findings: List[dict]


class SF1408ReportOut(BaseModel):
    overall_score: float
    criteria: List[CriterionOut]
    findings: List[dict]


class SF1408SnapshotOut(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    snapshot_date: date
    overall_score: Decimal
    criterion_1_score: Decimal
    criterion_2_score: Decimal
    criterion_3_score: Decimal
    criterion_4_score: Decimal
    criterion_5_score: Decimal
    criterion_6_score: Decimal
    criterion_7_score: Decimal
    criterion_8_score: Decimal
    criterion_9_score: Decimal
    criterion_10_score: Decimal
    findings: Optional[Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class AuditLogOut(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    table_name: str
    record_id: uuid.UUID
    action: str
    changed_by: uuid.UUID
    changed_at: datetime
    ip_address: Optional[str]
    user_agent: Optional[str]
    old_values: Optional[Any]
    new_values: Optional[Any]
    change_summary: Optional[str]
    session_id: Optional[str]

    model_config = {"from_attributes": True}
