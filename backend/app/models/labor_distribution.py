import uuid
from datetime import datetime
from enum import Enum
from decimal import Decimal
from sqlalchemy import String, DateTime, Numeric, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class DistributionStatus(str, Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    RECONCILED = "RECONCILED"
    FAILED = "FAILED"


class LaborDistributionRun(Base):
    __tablename__ = "labor_distribution_runs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    payroll_import_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("payroll_imports.id"), nullable=False)
    accounting_period_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("accounting_periods.id"), nullable=False)
    status: Mapped[DistributionStatus] = mapped_column(String(20), nullable=False, default=DistributionStatus.PENDING)
    total_direct_labor: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False, default=0)
    total_indirect_labor: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False, default=0)
    total_fringe_applied: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False, default=0)
    reconciliation_variance: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False, default=0)
    journal_entry_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("journal_entries.id"), nullable=True)
    run_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    run_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    payroll_import: Mapped["PayrollImport"] = relationship("PayrollImport", back_populates="labor_distribution_runs")
    accounting_period: Mapped["AccountingPeriod"] = relationship("AccountingPeriod", back_populates="labor_distribution_runs")
