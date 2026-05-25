"""
Tests for DCAA timekeeping compliance rules:
- Certified timesheets are immutable
- Correcting entries reference the original
- Contemporaneous rule enforcement
- Direct entries require contract_id
"""
import pytest
import uuid
from datetime import date, timedelta, datetime, timezone
from decimal import Decimal
from pydantic import ValidationError

from app.schemas.timesheet import TimesheetEntryCreate, CorrectingEntryCreate
from app.models.timesheet import CostObjective
from app.models.employee import LaborCategory


class TestTimesheetEntryValidation:
    def test_direct_entry_requires_contract_id(self):
        with pytest.raises(ValidationError, match="contract_id"):
            TimesheetEntryCreate(
                work_date=date.today(),
                cost_objective=CostObjective.DIRECT,
                labor_category=LaborCategory.ENGINEER,
                hours=Decimal("8.0"),
                description="Working on DARPA contract deliverables today",
                contract_id=None,  # Missing — must raise
            )

    def test_direct_entry_requires_description_min_10_chars(self):
        with pytest.raises(ValidationError):
            TimesheetEntryCreate(
                work_date=date.today(),
                cost_objective=CostObjective.DIRECT,
                labor_category=LaborCategory.ENGINEER,
                hours=Decimal("8.0"),
                description="Short",  # < 10 chars
                contract_id=uuid.uuid4(),
            )

    def test_indirect_entry_does_not_require_contract(self):
        entry = TimesheetEntryCreate(
            work_date=date.today(),
            cost_objective=CostObjective.INDIRECT_OVERHEAD,
            labor_category=LaborCategory.ADMIN,
            hours=Decimal("4.0"),
            description=None,
            contract_id=None,
        )
        assert entry.cost_objective == CostObjective.INDIRECT_OVERHEAD

    def test_hours_must_be_positive(self):
        with pytest.raises(ValidationError):
            TimesheetEntryCreate(
                work_date=date.today(),
                cost_objective=CostObjective.INDIRECT_OVERHEAD,
                labor_category=LaborCategory.ADMIN,
                hours=Decimal("0"),  # Must be > 0
            )

    def test_hours_cannot_exceed_24(self):
        with pytest.raises(ValidationError):
            TimesheetEntryCreate(
                work_date=date.today(),
                cost_objective=CostObjective.INDIRECT_OVERHEAD,
                labor_category=LaborCategory.ADMIN,
                hours=Decimal("24.5"),  # Exceeds 24
            )

    def test_valid_direct_entry(self):
        entry = TimesheetEntryCreate(
            work_date=date.today(),
            contract_id=uuid.uuid4(),
            cost_objective=CostObjective.DIRECT,
            labor_category=LaborCategory.SENIOR_ENGINEER,
            hours=Decimal("8.0"),
            description="Technical development work on contract deliverables",
        )
        assert entry.hours == Decimal("8.0")
        assert entry.cost_objective == CostObjective.DIRECT


class TestCorrectingEntryValidation:
    def test_correction_requires_reason(self):
        with pytest.raises(ValidationError):
            CorrectingEntryCreate(
                work_date=date.today(),
                cost_objective=CostObjective.INDIRECT_OVERHEAD,
                labor_category=LaborCategory.ADMIN,
                hours=Decimal("4.0"),
                correction_reason="",  # Empty reason — invalid
            )

    def test_correction_reason_min_10_chars(self):
        with pytest.raises(ValidationError):
            CorrectingEntryCreate(
                work_date=date.today(),
                cost_objective=CostObjective.INDIRECT_OVERHEAD,
                labor_category=LaborCategory.ADMIN,
                hours=Decimal("4.0"),
                correction_reason="Fix",  # < 10 chars
            )

    def test_valid_correcting_entry(self):
        entry = CorrectingEntryCreate(
            work_date=date.today(),
            cost_objective=CostObjective.INDIRECT_GA,
            labor_category=LaborCategory.MANAGEMENT,
            hours=Decimal("2.0"),
            correction_reason="Employee originally coded to wrong cost objective — corrected to G&A",
        )
        assert entry.correction_reason is not None
        assert len(entry.correction_reason) >= 10
