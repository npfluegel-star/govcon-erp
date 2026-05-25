import uuid
from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel, Field, model_validator
from typing import Optional, List
from app.models.journal_entry import EntryType, EntryStatus


class JournalEntryLineCreate(BaseModel):
    line_number: int = Field(..., ge=1)
    account_id: uuid.UUID
    contract_id: Optional[uuid.UUID] = None
    clin_id: Optional[uuid.UUID] = None
    debit_amount: Decimal = Field(Decimal("0"), ge=0)
    credit_amount: Decimal = Field(Decimal("0"), ge=0)
    description: Optional[str] = Field(None, max_length=300)
    is_precontract: bool = False

    @model_validator(mode="after")
    def exactly_one_side(self) -> "JournalEntryLineCreate":
        d = self.debit_amount or Decimal("0")
        c = self.credit_amount or Decimal("0")
        if (d > 0) == (c > 0):
            raise ValueError("Exactly one of debit_amount or credit_amount must be non-zero per line")
        return self


class JournalEntryLineOut(BaseModel):
    id: uuid.UUID
    journal_entry_id: uuid.UUID
    organization_id: uuid.UUID
    line_number: int
    account_id: uuid.UUID
    contract_id: Optional[uuid.UUID]
    clin_id: Optional[uuid.UUID]
    debit_amount: Decimal
    credit_amount: Decimal
    description: Optional[str]
    is_precontract: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class JournalEntryCreate(BaseModel):
    organization_id: uuid.UUID
    accounting_period_id: uuid.UUID
    entry_date: date
    description: str = Field(..., min_length=1, max_length=500)
    entry_type: EntryType = EntryType.STANDARD
    reference_type: Optional[str] = Field(None, max_length=50)
    reference_id: Optional[uuid.UUID] = None
    notes: Optional[str] = None
    lines: List[JournalEntryLineCreate] = Field(..., min_length=2)

    @model_validator(mode="after")
    def must_balance(self) -> "JournalEntryCreate":
        total_debit = sum(l.debit_amount for l in self.lines)
        total_credit = sum(l.credit_amount for l in self.lines)
        if total_debit != total_credit:
            raise ValueError(f"Journal entry does not balance: debits={total_debit}, credits={total_credit}")
        return self


class JournalEntryUpdate(BaseModel):
    description: Optional[str] = None
    notes: Optional[str] = None


class JournalEntryOut(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    accounting_period_id: uuid.UUID
    entry_number: str
    entry_date: date
    description: str
    entry_type: EntryType
    status: EntryStatus
    created_by: uuid.UUID
    approved_by: Optional[uuid.UUID]
    approved_at: Optional[datetime]
    posted_by: Optional[uuid.UUID]
    posted_at: Optional[datetime]
    reference_type: Optional[str]
    reference_id: Optional[uuid.UUID]
    notes: Optional[str]
    lines: List[JournalEntryLineOut] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
