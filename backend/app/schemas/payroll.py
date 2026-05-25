import uuid
from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel, Field
from typing import Optional, List, Any
from app.models.payroll import PayrollSource, PayrollStatus


class PayrollLineItemCreate(BaseModel):
    employee_id: uuid.UUID
    gross_wages: Decimal = Field(Decimal("0"), ge=0)
    employer_fica: Decimal = Field(Decimal("0"), ge=0)
    employer_futa: Decimal = Field(Decimal("0"), ge=0)
    employer_suta: Decimal = Field(Decimal("0"), ge=0)
    health_insurance_employer: Decimal = Field(Decimal("0"), ge=0)
    dental_vision_employer: Decimal = Field(Decimal("0"), ge=0)
    retirement_employer_match: Decimal = Field(Decimal("0"), ge=0)
    workers_comp: Decimal = Field(Decimal("0"), ge=0)
    other_benefits: Decimal = Field(Decimal("0"), ge=0)


class PayrollImportCreate(BaseModel):
    organization_id: uuid.UUID
    import_date: date
    payroll_period_start: date
    payroll_period_end: date
    source: PayrollSource = PayrollSource.MANUAL
    raw_data: Optional[Any] = None
    line_items: List[PayrollLineItemCreate] = Field(..., min_length=1)


class PayrollLineItemOut(BaseModel):
    id: uuid.UUID
    payroll_import_id: uuid.UUID
    organization_id: uuid.UUID
    employee_id: uuid.UUID
    gross_wages: Decimal
    employer_fica: Decimal
    employer_futa: Decimal
    employer_suta: Decimal
    health_insurance_employer: Decimal
    dental_vision_employer: Decimal
    retirement_employer_match: Decimal
    workers_comp: Decimal
    other_benefits: Decimal
    total_labor_cost: Decimal
    created_at: datetime

    model_config = {"from_attributes": True}


class PayrollImportOut(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    import_date: date
    payroll_period_start: date
    payroll_period_end: date
    source: PayrollSource
    status: PayrollStatus
    total_gross_payroll: Decimal
    total_employer_taxes: Decimal
    total_benefits: Decimal
    imported_by: uuid.UUID
    line_items: List[PayrollLineItemOut] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
