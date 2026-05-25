import uuid
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import String, DateTime, Date, Numeric, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.database import Base


class SF1408ReadinessSnapshot(Base):
    __tablename__ = "sf1408_readiness_snapshots"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    snapshot_date: Mapped[date] = mapped_column(Date, nullable=False)
    overall_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    criterion_1_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    criterion_2_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    criterion_3_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    criterion_4_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    criterion_5_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    criterion_6_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    criterion_7_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    criterion_8_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    criterion_9_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    criterion_10_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    findings: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
