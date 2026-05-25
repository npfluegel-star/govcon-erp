import uuid
from datetime import datetime, date
from pydantic import BaseModel, Field
from typing import Optional
from app.models.accounting_period import PeriodStatus


class PeriodCreate(BaseModel):
    organization_id: uuid.UUID
    period_name: str = Field(..., max_length=20)
    fiscal_year: int = Field(..., ge=2000, le=2100)
    period_number: int = Field(..., ge=1, le=12)
    start_date: date
    end_date: date


class PeriodUpdate(BaseModel):
    period_name: Optional[str] = None


class PeriodOut(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    period_name: str
    fiscal_year: int
    period_number: int
    start_date: date
    end_date: date
    status: PeriodStatus
    closed_at: Optional[datetime]
    closed_by: Optional[uuid.UUID]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
