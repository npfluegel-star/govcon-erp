import uuid
from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel, Field
from typing import Optional
from app.models.contract import ContractType, ContractStatus


class ContractCreate(BaseModel):
    organization_id: uuid.UUID
    contract_number: str = Field(..., max_length=100)
    contract_title: Optional[str] = Field(None, max_length=300)
    awarding_agency: Optional[str] = Field(None, max_length=200)
    contracting_officer_name: Optional[str] = Field(None, max_length=200)
    contracting_officer_email: Optional[str] = Field(None, max_length=200)
    contract_type: ContractType
    status: ContractStatus = ContractStatus.PROSPECT
    period_of_performance_start: Optional[date] = None
    period_of_performance_end: Optional[date] = None
    total_obligated_amount: Optional[Decimal] = None
    ceiling_amount: Optional[Decimal] = None
    funded_amount: Optional[Decimal] = None
    description: Optional[str] = None
    notes: Optional[str] = None


class ContractUpdate(BaseModel):
    contract_title: Optional[str] = None
    awarding_agency: Optional[str] = None
    contracting_officer_name: Optional[str] = None
    contracting_officer_email: Optional[str] = None
    contract_type: Optional[ContractType] = None
    status: Optional[ContractStatus] = None
    period_of_performance_start: Optional[date] = None
    period_of_performance_end: Optional[date] = None
    total_obligated_amount: Optional[Decimal] = None
    ceiling_amount: Optional[Decimal] = None
    funded_amount: Optional[Decimal] = None
    description: Optional[str] = None
    notes: Optional[str] = None


class ContractOut(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    contract_number: str
    contract_title: Optional[str]
    awarding_agency: Optional[str]
    contracting_officer_name: Optional[str]
    contracting_officer_email: Optional[str]
    contract_type: ContractType
    status: ContractStatus
    period_of_performance_start: Optional[date]
    period_of_performance_end: Optional[date]
    total_obligated_amount: Optional[Decimal]
    ceiling_amount: Optional[Decimal]
    funded_amount: Optional[Decimal]
    description: Optional[str]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
