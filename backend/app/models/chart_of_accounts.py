import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, Boolean, DateTime, Text, ForeignKey, func, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class AccountType(str, Enum):
    ASSET = "ASSET"
    LIABILITY = "LIABILITY"
    EQUITY = "EQUITY"
    REVENUE = "REVENUE"
    EXPENSE = "EXPENSE"


class CostType(str, Enum):
    DIRECT = "DIRECT"
    INDIRECT = "INDIRECT"
    UNALLOWABLE = "UNALLOWABLE"
    GENERAL = "GENERAL"


class IndirectPool(str, Enum):
    FRINGE = "FRINGE"
    OVERHEAD = "OVERHEAD"
    GA = "GA"


class ChartOfAccounts(Base):
    __tablename__ = "chart_of_accounts"
    __table_args__ = (
        UniqueConstraint("organization_id", "account_number", name="uq_account_number_per_org"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    account_number: Mapped[str] = mapped_column(String(20), nullable=False)
    account_name: Mapped[str] = mapped_column(String(200), nullable=False)
    account_type: Mapped[AccountType] = mapped_column(String(20), nullable=False)
    cost_type: Mapped[CostType] = mapped_column(String(20), nullable=False)
    indirect_pool_assignment: Mapped[IndirectPool | None] = mapped_column(String(20), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    parent_account_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("chart_of_accounts.id"), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    organization: Mapped["Organization"] = relationship("Organization", back_populates="chart_of_accounts")
    parent_account: Mapped["ChartOfAccounts | None"] = relationship("ChartOfAccounts", remote_side="ChartOfAccounts.id", foreign_keys=[parent_account_id])
    child_accounts: Mapped[list["ChartOfAccounts"]] = relationship("ChartOfAccounts", back_populates="parent_account", foreign_keys=[parent_account_id])
    journal_entry_lines: Mapped[list["JournalEntryLine"]] = relationship("JournalEntryLine", back_populates="account")
