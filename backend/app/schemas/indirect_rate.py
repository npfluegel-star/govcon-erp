import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field
from typing import Optional, List
from app.models.indirect_rate import AllocationBase, RateType


class PoolCreate(BaseModel):
    organization_id: uuid.UUID
    pool_name: str = Field(..., max_length=100)
    pool_type: str  # FRINGE | OVERHEAD | GA
    fiscal_year: int = Field(..., ge=2000, le=2100)
    allocation_base: AllocationBase
    description: Optional[str] = None
    is_active: bool = True


class PoolUpdate(BaseModel):
    pool_name: Optional[str] = None
    allocation_base: Optional[AllocationBase] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class PoolOut(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    pool_name: str
    pool_type: str
    fiscal_year: int
    allocation_base: AllocationBase
    description: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class RateCalculationRequest(BaseModel):
    pool_id: uuid.UUID
    period_id: uuid.UUID
    rate_type: RateType = RateType.ACTUAL
    notes: Optional[str] = None


class RateCalculationOut(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    indirect_rate_pool_id: uuid.UUID
    accounting_period_id: uuid.UUID
    rate_type: RateType
    total_pool_costs: Decimal
    total_allocation_base: Decimal
    calculated_rate: Decimal
    variance_from_provisional: Optional[Decimal]
    calculated_at: datetime
    calculated_by: uuid.UUID
    approved_by: Optional[uuid.UUID]
    notes: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}
