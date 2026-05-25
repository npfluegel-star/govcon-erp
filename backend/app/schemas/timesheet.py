import uuid
from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel, Field, model_validator
from typing import Optional, List
from app.models.timesheet import TimesheetStatus, CostObjective
from app.models.employee import LaborCategory


class TimesheetEntryCreate(BaseModel):
    work_date: date
    contract_id: Optional[uuid.UUID] = None
    clin_id: Optional[uuid.UUID] = None
    labor_category: LaborCategory
    cost_objective: CostObjective
    hours: Decimal = Field(..., gt=0, le=24)
    description: Optional[str] = None

    @model_validator(mode="after")
    def direct_requires_description(self) -> "TimesheetEntryCreate":
        if self.cost_objective == CostObjective.DIRECT:
            if not self.description or len(self.description.strip()) < 10:
                raise ValueError("Direct time entries require a description of at least 10 characters")
            if self.contract_id is None:
                raise ValueError("Direct time entries must be linked to a contract")
        return self


class TimesheetEntryOut(BaseModel):
    id: uuid.UUID
    timesheet_id: uuid.UUID
    organization_id: uuid.UUID
    employee_id: uuid.UUID
    work_date: date
    contract_id: Optional[uuid.UUID]
    clin_id: Optional[uuid.UUID]
    labor_category: str
    cost_objective: CostObjective
    hours: Decimal
    description: Optional[str]
    is_correcting_entry: bool
    original_entry_id: Optional[uuid.UUID]
    correction_reason: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class TimesheetCreate(BaseModel):
    organization_id: uuid.UUID
    employee_id: uuid.UUID
    week_start_date: date


class TimesheetCertify(BaseModel):
    certification_signature: str = Field(..., min_length=5)


class TimesheetReject(BaseModel):
    reason: str = Field(..., min_length=10)


class CorrectingEntryCreate(BaseModel):
    work_date: date
    contract_id: Optional[uuid.UUID] = None
    clin_id: Optional[uuid.UUID] = None
    labor_category: LaborCategory
    cost_objective: CostObjective
    hours: Decimal = Field(..., gt=0, le=24)
    description: Optional[str] = None
    correction_reason: str = Field(..., min_length=10)


class TimesheetOut(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    employee_id: uuid.UUID
    week_start_date: date
    status: TimesheetStatus
    submitted_at: Optional[datetime]
    submitted_by: Optional[uuid.UUID]
    approved_at: Optional[datetime]
    approved_by: Optional[uuid.UUID]
    rejected_at: Optional[datetime]
    rejected_reason: Optional[str]
    employee_certification_signature: Optional[str]
    employee_certified_at: Optional[datetime]
    supervisor_certification_signature: Optional[str]
    supervisor_certified_at: Optional[datetime]
    total_hours: Decimal
    entries: List[TimesheetEntryOut] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
