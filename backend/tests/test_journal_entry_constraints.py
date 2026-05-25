"""
Tests for journal entry compliance rules:
- Balanced entry enforcement (debits == credits)
- Exactly one side (debit XOR credit) per line
- Segregation of duties is enforced at API level (tested separately)
"""
import pytest
import uuid
from decimal import Decimal
from pydantic import ValidationError

from app.schemas.journal_entry import JournalEntryCreate, JournalEntryLineCreate


class TestJournalEntryBalance:
    def _make_entry(self, lines):
        return JournalEntryCreate(
            organization_id=uuid.uuid4(),
            accounting_period_id=uuid.uuid4(),
            entry_date="2025-01-15",
            description="Test journal entry for compliance validation",
            lines=lines,
        )

    def test_balanced_entry_passes(self):
        lines = [
            JournalEntryLineCreate(
                line_number=1,
                account_id=uuid.uuid4(),
                debit_amount=Decimal("1000.00"),
                credit_amount=Decimal("0"),
            ),
            JournalEntryLineCreate(
                line_number=2,
                account_id=uuid.uuid4(),
                debit_amount=Decimal("0"),
                credit_amount=Decimal("1000.00"),
            ),
        ]
        entry = self._make_entry(lines)
        assert len(entry.lines) == 2

    def test_unbalanced_entry_rejected(self):
        with pytest.raises(ValidationError, match="balance"):
            self._make_entry([
                JournalEntryLineCreate(
                    line_number=1,
                    account_id=uuid.uuid4(),
                    debit_amount=Decimal("1000.00"),
                    credit_amount=Decimal("0"),
                ),
                JournalEntryLineCreate(
                    line_number=2,
                    account_id=uuid.uuid4(),
                    debit_amount=Decimal("0"),
                    credit_amount=Decimal("999.00"),  # Doesn't balance
                ),
            ])

    def test_minimum_two_lines_required(self):
        with pytest.raises(ValidationError):
            self._make_entry([
                JournalEntryLineCreate(
                    line_number=1,
                    account_id=uuid.uuid4(),
                    debit_amount=Decimal("1000.00"),
                    credit_amount=Decimal("0"),
                ),
            ])


class TestJournalEntryLineConstraints:
    def test_debit_xor_credit_enforced(self):
        with pytest.raises(ValidationError, match="Exactly one"):
            JournalEntryLineCreate(
                line_number=1,
                account_id=uuid.uuid4(),
                debit_amount=Decimal("500.00"),
                credit_amount=Decimal("500.00"),  # Both non-zero — invalid
            )

    def test_both_zero_rejected(self):
        with pytest.raises(ValidationError, match="Exactly one"):
            JournalEntryLineCreate(
                line_number=1,
                account_id=uuid.uuid4(),
                debit_amount=Decimal("0"),
                credit_amount=Decimal("0"),  # Both zero — invalid
            )

    def test_negative_debit_rejected(self):
        with pytest.raises(ValidationError):
            JournalEntryLineCreate(
                line_number=1,
                account_id=uuid.uuid4(),
                debit_amount=Decimal("-100.00"),
                credit_amount=Decimal("0"),
            )

    def test_valid_debit_line(self):
        line = JournalEntryLineCreate(
            line_number=1,
            account_id=uuid.uuid4(),
            debit_amount=Decimal("1500.00"),
            credit_amount=Decimal("0"),
        )
        assert line.debit_amount == Decimal("1500.00")
        assert line.credit_amount == Decimal("0")

    def test_valid_credit_line(self):
        line = JournalEntryLineCreate(
            line_number=2,
            account_id=uuid.uuid4(),
            debit_amount=Decimal("0"),
            credit_amount=Decimal("750.00"),
        )
        assert line.credit_amount == Decimal("750.00")

    def test_precontract_flag_on_line(self):
        line = JournalEntryLineCreate(
            line_number=1,
            account_id=uuid.uuid4(),
            debit_amount=Decimal("500.00"),
            credit_amount=Decimal("0"),
            is_precontract=True,
        )
        assert line.is_precontract is True
