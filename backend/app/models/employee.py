import uuid
from datetime import datetime, date
from enum import Enum
from decimal import Decimal
from sqlalchemy import String, Boolean, DateTime, Date, Numeric, ForeignKey, func, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class LaborCategory(str, Enum):
    PRINCIPAL_INVESTIGATOR = "PRINCIPAL_INVESTIGATOR"
    SENIOR_ENGINEER = "SENIOR_ENGINEER"
    ENGINEER = "ENGINEER"
    TECHNICIAN = "TECHNICIAN"
    ADMIN = "ADMIN"
    MANAGEMENT = "MANAGEMENT"
    OTHER = "OTHER"


class EmploymentType(str, Enum):
    FULL_TIME = "FULL_TIME"
    PART_TIME = "PART_TIME"
    CONTRACTOR = "CONTRACTOR"


class Employee(Base):
    __tablename__ = "employees"
    __table_args__ = (
        UniqueConstraint("organization_id", "employee_number", name="uq_employee_number_per_org"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    employee_number: Mapped[str] = mapped_column(String(50), nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    labor_category: Mapped[LaborCategory] = mapped_column(String(40), nullable=False, default=LaborCategory.OTHER)
    employment_type: Mapped[EmploymentType] = mapped_column(String(20), nullable=False, default=EmploymentType.FULL_TIME)
    hire_date: Mapped[date] = mapped_column(Date, nullable=False)
    termination_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    standard_hours_per_week: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=40)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    organization: Mapped["Organization"] = relationship("Organization", back_populates="employees")
    user: Mapped["User | None"] = relationship("User", back_populates="employee")
    timesheets: Mapped[list["Timesheet"]] = relationship("Timesheet", back_populates="employee", lazy="select")
    payroll_line_items: Mapped[list["PayrollLineItem"]] = relationship("PayrollLineItem", back_populates="employee", lazy="select")
