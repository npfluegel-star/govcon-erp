import uuid
from datetime import datetime, date
from enum import Enum
from decimal import Decimal
from sqlalchemy import String, Boolean, DateTime, Date, Numeric, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class CLINType(str, Enum):
    COST = "COST"
    FIXED_PRICE = "FIXED_PRICE"
    TM = "TM"
    INFORMATIONAL = "INFORMATIONAL"


class ContractCLIN(Base):
    __tablename__ = "contract_clins"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    contract_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("contracts.id"), nullable=False)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    clin_number: Mapped[str] = mapped_column(String(50), nullable=False)
    clin_title: Mapped[str | None] = mapped_column(String(300), nullable=True)
    clin_type: Mapped[CLINType] = mapped_column(String(20), nullable=False)
    funded_amount: Mapped[Decimal | None] = mapped_column(Numeric(15, 2), nullable=True)
    ceiling_amount: Mapped[Decimal | None] = mapped_column(Numeric(15, 2), nullable=True)
    unit_of_measure: Mapped[str | None] = mapped_column(String(50), nullable=True)
    quantity: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    unit_price: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    period_of_performance_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    period_of_performance_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    contract: Mapped["Contract"] = relationship("Contract", back_populates="clins")
    timesheet_entries: Mapped[list["TimesheetEntry"]] = relationship("TimesheetEntry", back_populates="clin")
    journal_entry_lines: Mapped[list["JournalEntryLine"]] = relationship("JournalEntryLine", back_populates="clin")
