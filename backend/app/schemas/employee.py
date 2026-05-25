import uuid
from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel, Field
from typing import Optional
from app.models.employee import LaborCategory, EmploymentType


class EmployeeCreate(BaseModel):
    organization_id: uuid.UUID
    user_id: Optional[uuid.UUID] = None
    employee_number: str = Field(..., max_length=50)
    first_name: str = Field(..., max_length=100)
    last_name: str = Field(..., max_length=100)
    labor_category: LaborCategory = LaborCategory.OTHER
    employment_type: EmploymentType = EmploymentType.FULL_TIME
    hire_date: date
    termination_date: Optional[date] = None
    standard_hours_per_week: Decimal = Field(Decimal("40"), ge=0, le=168)
    is_active: bool = True


class EmployeeUpdate(BaseModel):
    user_id: Optional[uuid.UUID] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    labor_category: Optional[LaborCategory] = None
    employment_type: Optional[EmploymentType] = None
    hire_date: Optional[date] = None
    termination_date: Optional[date] = None
    standard_hours_per_week: Optional[Decimal] = None
    is_active: Optional[bool] = None


class EmployeeOut(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    user_id: Optional[uuid.UUID]
    employee_number: str
    first_name: str
    last_name: str
    labor_category: LaborCategory
    employment_type: EmploymentType
    hire_date: date
    termination_date: Optional[date]
    standard_hours_per_week: Decimal
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
