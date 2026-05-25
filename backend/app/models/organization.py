import uuid
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(300), nullable=False)
    cage_code: Mapped[str | None] = mapped_column(String(10), nullable=True)
    duns_uei: Mapped[str | None] = mapped_column(String(50), nullable=True)
    fiscal_year_start_month: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    address_line1: Mapped[str | None] = mapped_column(String(300), nullable=True)
    address_line2: Mapped[str | None] = mapped_column(String(300), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str | None] = mapped_column(String(2), nullable=True)
    zip: Mapped[str | None] = mapped_column(String(10), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    users: Mapped[list["User"]] = relationship("User", back_populates="organization", lazy="select")
    employees: Mapped[list["Employee"]] = relationship("Employee", back_populates="organization", lazy="select")
    chart_of_accounts: Mapped[list["ChartOfAccounts"]] = relationship("ChartOfAccounts", back_populates="organization", lazy="select")
    contracts: Mapped[list["Contract"]] = relationship("Contract", back_populates="organization", lazy="select")
    accounting_periods: Mapped[list["AccountingPeriod"]] = relationship("AccountingPeriod", back_populates="organization", lazy="select")
