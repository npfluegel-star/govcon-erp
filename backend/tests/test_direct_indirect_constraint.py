"""
Tests for SF 1408 Criterion 1 enforcement:
- Direct cost accounts require a contract_id
- Indirect/unallowable accounts cannot have a contract_id
These constraints are enforced at service layer AND database level.
"""
import pytest
import uuid
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException

from app.routers.journal_entries import _validate_lines
from app.schemas.journal_entry import JournalEntryLineCreate
from app.models.chart_of_accounts import ChartOfAccounts, CostType, AccountType


class MockAccount:
    def __init__(self, cost_type: CostType, number="5100"):
        self.id = uuid.uuid4()
        self.cost_type = cost_type
        self.account_number = number
        self.account_name = f"Test {cost_type.value} Account"


@pytest.mark.asyncio
async def test_direct_account_without_contract_raises():
    """SF 1408 Criterion 1: Direct costs must identify a contract."""
    mock_account = MockAccount(CostType.DIRECT)

    lines = [
        JournalEntryLineCreate(
            line_number=1,
            account_id=mock_account.id,
            debit_amount=Decimal("1000.00"),
            credit_amount=Decimal("0"),
            contract_id=None,  # Missing contract — must fail
        )
    ]

    mock_db = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_account
    mock_db.execute.return_value = mock_result

    with pytest.raises(HTTPException) as exc_info:
        await _validate_lines(mock_db, uuid.uuid4(), lines)

    assert exc_info.value.status_code == 422
    assert "contract_id is required" in exc_info.value.detail


@pytest.mark.asyncio
async def test_indirect_account_with_contract_raises():
    """SF 1408 Criterion 1: Indirect costs cannot be linked to a specific contract."""
    mock_account = MockAccount(CostType.INDIRECT, "7100")

    lines = [
        JournalEntryLineCreate(
            line_number=1,
            account_id=mock_account.id,
            debit_amount=Decimal("500.00"),
            credit_amount=Decimal("0"),
            contract_id=uuid.uuid4(),  # Contract on indirect — must fail
        )
    ]

    mock_db = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_account
    mock_db.execute.return_value = mock_result

    with pytest.raises(HTTPException) as exc_info:
        await _validate_lines(mock_db, uuid.uuid4(), lines)

    assert exc_info.value.status_code == 422
    assert "cannot be linked to a contract" in exc_info.value.detail


@pytest.mark.asyncio
async def test_unallowable_account_with_contract_raises():
    """SF 1408 Criterion 8: Unallowable costs must never be linked to contracts."""
    mock_account = MockAccount(CostType.UNALLOWABLE, "9100")

    lines = [
        JournalEntryLineCreate(
            line_number=1,
            account_id=mock_account.id,
            debit_amount=Decimal("200.00"),
            credit_amount=Decimal("0"),
            contract_id=uuid.uuid4(),  # Unallowable on contract — critical violation
        )
    ]

    mock_db = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_account
    mock_db.execute.return_value = mock_result

    with pytest.raises(HTTPException) as exc_info:
        await _validate_lines(mock_db, uuid.uuid4(), lines)

    assert exc_info.value.status_code == 422
    assert "UNALLOWABLE" in exc_info.value.detail


@pytest.mark.asyncio
async def test_direct_account_with_contract_passes():
    """Direct account + contract_id is the correct combination."""
    mock_account = MockAccount(CostType.DIRECT, "5100")

    lines = [
        JournalEntryLineCreate(
            line_number=1,
            account_id=mock_account.id,
            debit_amount=Decimal("3000.00"),
            credit_amount=Decimal("0"),
            contract_id=uuid.uuid4(),  # Required for direct — passes
        )
    ]

    mock_db = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_account
    mock_db.execute.return_value = mock_result

    # Should not raise
    await _validate_lines(mock_db, uuid.uuid4(), lines)


@pytest.mark.asyncio
async def test_indirect_account_without_contract_passes():
    """Indirect account without contract_id is correct — indirect costs go to pools."""
    mock_account = MockAccount(CostType.INDIRECT, "7200")

    lines = [
        JournalEntryLineCreate(
            line_number=1,
            account_id=mock_account.id,
            debit_amount=Decimal("5000.00"),
            credit_amount=Decimal("0"),
            contract_id=None,  # No contract on indirect — correct
        )
    ]

    mock_db = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_account
    mock_db.execute.return_value = mock_result

    # Should not raise
    await _validate_lines(mock_db, uuid.uuid4(), lines)
