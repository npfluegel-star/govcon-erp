import uuid
from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel, Field
from typing import Optional
from app.models.contract_clin import CLINType


class CLINCreate(BaseModel):
    organization_id: uuid.UUID
    clin_number: str = Field(..., max_length=50)
    clin_title: Optional[str] = Field(None, max_length=300)
    clin_type: CLINType
    funded_amount: Optional[Decimal] = None
    ceiling_amount: Optional[Decimal] = None
    unit_of_measure: Optional[str] = Field(None, max_length=50)
    quantity: Optional[Decimal] = None
    unit_price: Optional[Decimal] = None
    period_of_performance_start: Optional[date] = None
    period_of_performance_end: Optional[date] = None
    is_active: bool = True


class CLINUpdate(BaseModel):
    clin_title: Optional[str] = None
    clin_type: Optional[CLINType] = None
    funded_amount: Optional[Decimal] = None
    ceiling_amount: Optional[Decimal] = None
    unit_of_measure: Optional[str] = None
    quantity: Optional[Decimal] = None
    unit_price: Optional[Decimal] = None
    period_of_performance_start: Optional[date] = None
    period_of_performance_end: Optional[date] = None
    is_active: Optional[bool] = None


class CLINOut(BaseModel):
    id: uuid.UUID
    contract_id: uuid.UUID
    organization_id: uuid.UUID
    clin_number: str
    clin_title: Optional[str]
    clin_type: CLINType
    funded_amount: Optional[Decimal]
    ceiling_amount: Optional[Decimal]
    unit_of_measure: Optional[str]
    quantity: Optional[Decimal]
    unit_price: Optional[Decimal]
    period_of_performance_start: Optional[date]
    period_of_performance_end: Optional[date]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
