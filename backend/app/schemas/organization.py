import uuid
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class OrganizationCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=300)
    cage_code: Optional[str] = Field(None, max_length=10)
    duns_uei: Optional[str] = Field(None, max_length=50)
    fiscal_year_start_month: int = Field(1, ge=1, le=12)
    address_line1: Optional[str] = Field(None, max_length=300)
    address_line2: Optional[str] = Field(None, max_length=300)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=2)
    zip: Optional[str] = Field(None, max_length=10)


class OrganizationUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=300)
    cage_code: Optional[str] = None
    duns_uei: Optional[str] = None
    fiscal_year_start_month: Optional[int] = Field(None, ge=1, le=12)
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None


class OrganizationOut(BaseModel):
    id: uuid.UUID
    name: str
    cage_code: Optional[str]
    duns_uei: Optional[str]
    fiscal_year_start_month: int
    address_line1: Optional[str]
    address_line2: Optional[str]
    city: Optional[str]
    state: Optional[str]
    zip: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
