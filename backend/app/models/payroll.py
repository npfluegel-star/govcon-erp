import uuid
from datetime import datetime, date
from enum import Enum
from decimal import Decimal
from sqlalchemy import String, DateTime, Date, Numeric, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.database import Base


class PayrollSource(str, Enum):
    MANUAL = "MANUAL"
    GOVCONPAY = "GOVCONPAY"
    PAYLOCITY = "PAYLOCITY"
    GUSTO = "GUSTO"
    ADP = "ADP"
    RIPPLING = "RIPPLING"
    OTHER = "OTHER"


class PayrollStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class PayrollImport(Base):
    __tablename__ = "payroll_imports"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    import_date: Mapped[date] = mapped_column(Date, nullable=False)
    payroll_period_start: Mapped[date] = mapped_column(Date, nullable=False)
    payroll_period_end: Mapped[date] = mapped_column(Date, nullable=False)
    source: Mapped[PayrollSource] = mapped_column(String(20), nullable=False, default=PayrollSource.MANUAL)
    status: Mapped[PayrollStatus] = mapped_column(String(20), nullable=False, default=PayrollStatus.PENDING)
    total_gross_payroll: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False, default=0)
    total_employer_taxes: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False, default=0)
    total_benefits: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False, default=0)
    raw_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    imported_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    line_items: Mapped[list["PayrollLineItem"]] = relationship("PayrollLineItem", back_populates="payroll_import", cascade="all, delete-orphan")
    labor_distribution_runs: Mapped[list["LaborDistributionRun"]] = relationship("LaborDistributionRun", back_populates="payroll_import")


class PayrollLineItem(Base):
    __tablename__ = "payroll_line_items"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    payroll_import_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("payroll_imports.id"), nullable=False)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    employee_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    gross_wages: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    employer_fica: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    employer_futa: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    employer_suta: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    health_insurance_employer: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    dental_vision_employer: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    retirement_employer_match: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    workers_comp: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    other_benefits: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    total_labor_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    payroll_import: Mapped["PayrollImport"] = relationship("PayrollImport", back_populates="line_items")
    employee: Mapped["Employee"] = relationship("Employee", back_populates="payroll_line_items")
