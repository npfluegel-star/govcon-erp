import uuid
from datetime import datetime
from enum import Enum
from decimal import Decimal
from sqlalchemy import String, Boolean, DateTime, Integer, Numeric, Text, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class AllocationBase(str, Enum):
    DIRECT_LABOR_DOLLARS = "DIRECT_LABOR_DOLLARS"
    DIRECT_LABOR_HOURS = "DIRECT_LABOR_HOURS"
    TOTAL_DIRECT_COSTS = "TOTAL_DIRECT_COSTS"
    MODIFIED_TOTAL_DIRECT_COSTS = "MODIFIED_TOTAL_DIRECT_COSTS"
    REVENUE = "REVENUE"
    CUSTOM = "CUSTOM"


class RateType(str, Enum):
    ACTUAL = "ACTUAL"
    PROVISIONAL = "PROVISIONAL"
    FORWARD_PRICING = "FORWARD_PRICING"
    FINAL = "FINAL"


class IndirectRatePool(Base):
    __tablename__ = "indirect_rate_pools"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    pool_name: Mapped[str] = mapped_column(String(100), nullable=False)
    pool_type: Mapped[str] = mapped_column(String(20), nullable=False)  # FRINGE | OVERHEAD | GA
    fiscal_year: Mapped[int] = mapped_column(Integer, nullable=False)
    allocation_base: Mapped[AllocationBase] = mapped_column(String(40), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    calculations: Mapped[list["IndirectRateCalculation"]] = relationship("IndirectRateCalculation", back_populates="pool")


class IndirectRateCalculation(Base):
    __tablename__ = "indirect_rate_calculations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    indirect_rate_pool_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("indirect_rate_pools.id"), nullable=False)
    accounting_period_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("accounting_periods.id"), nullable=False)
    rate_type: Mapped[RateType] = mapped_column(String(20), nullable=False)
    total_pool_costs: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    total_allocation_base: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    calculated_rate: Mapped[Decimal] = mapped_column(Numeric(8, 6), nullable=False)
    variance_from_provisional: Mapped[Decimal | None] = mapped_column(Numeric(8, 6), nullable=True)
    calculated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    calculated_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    approved_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    pool: Mapped["IndirectRatePool"] = relationship("IndirectRatePool", back_populates="calculations")
    accounting_period: Mapped["AccountingPeriod"] = relationship("AccountingPeriod", back_populates="indirect_rate_calculations")
