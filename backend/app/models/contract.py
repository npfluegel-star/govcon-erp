import uuid
from datetime import datetime, date
from enum import Enum
from decimal import Decimal
from sqlalchemy import String, Boolean, DateTime, Date, Numeric, Text, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class ContractType(str, Enum):
    CPFF = "CPFF"
    CPAF = "CPAF"
    TM = "TM"
    FFP = "FFP"
    SBIR_PHASE1 = "SBIR_PHASE1"
    SBIR_PHASE2 = "SBIR_PHASE2"
    SBIR_PHASE3 = "SBIR_PHASE3"
    STTR = "STTR"
    IDIQ = "IDIQ"
    BPA = "BPA"
    OTHER = "OTHER"


class ContractStatus(str, Enum):
    PROSPECT = "PROSPECT"
    PRE_CONTRACT = "PRE_CONTRACT"
    ACTIVE = "ACTIVE"
    COMPLETE = "COMPLETE"
    TERMINATED = "TERMINATED"


class Contract(Base):
    __tablename__ = "contracts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    contract_number: Mapped[str] = mapped_column(String(100), nullable=False)
    contract_title: Mapped[str | None] = mapped_column(String(300), nullable=True)
    awarding_agency: Mapped[str | None] = mapped_column(String(200), nullable=True)
    contracting_officer_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    contracting_officer_email: Mapped[str | None] = mapped_column(String(200), nullable=True)
    contract_type: Mapped[ContractType] = mapped_column(String(20), nullable=False)
    status: Mapped[ContractStatus] = mapped_column(String(20), nullable=False, default=ContractStatus.PROSPECT)
    period_of_performance_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    period_of_performance_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    total_obligated_amount: Mapped[Decimal | None] = mapped_column(Numeric(15, 2), nullable=True)
    ceiling_amount: Mapped[Decimal | None] = mapped_column(Numeric(15, 2), nullable=True)
    funded_amount: Mapped[Decimal | None] = mapped_column(Numeric(15, 2), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    organization: Mapped["Organization"] = relationship("Organization", back_populates="contracts")
    clins: Mapped[list["ContractCLIN"]] = relationship("ContractCLIN", back_populates="contract", lazy="select")
    journal_entry_lines: Mapped[list["JournalEntryLine"]] = relationship("JournalEntryLine", back_populates="contract")
    timesheet_entries: Mapped[list["TimesheetEntry"]] = relationship("TimesheetEntry", back_populates="contract")
