import uuid
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional
from app.models.chart_of_accounts import AccountType, CostType, IndirectPool


class AccountCreate(BaseModel):
    organization_id: uuid.UUID
    account_number: str = Field(..., max_length=20)
    account_name: str = Field(..., max_length=200)
    account_type: AccountType
    cost_type: CostType
    indirect_pool_assignment: Optional[IndirectPool] = None
    is_active: bool = True
    parent_account_id: Optional[uuid.UUID] = None
    description: Optional[str] = None


class AccountUpdate(BaseModel):
    account_name: Optional[str] = None
    account_type: Optional[AccountType] = None
    cost_type: Optional[CostType] = None
    indirect_pool_assignment: Optional[IndirectPool] = None
    is_active: Optional[bool] = None
    parent_account_id: Optional[uuid.UUID] = None
    description: Optional[str] = None


class AccountOut(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    account_number: str
    account_name: str
    account_type: AccountType
    cost_type: CostType
    indirect_pool_assignment: Optional[IndirectPool]
    is_active: bool
    parent_account_id: Optional[uuid.UUID]
    description: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
