"""
Indirect rate pool calculation engine.
Computes fringe, overhead, and G&A rates from GL balances.
"""
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func as sqlfunc
from app.models.chart_of_accounts import ChartOfAccounts, CostType, IndirectPool
from app.models.journal_entry import JournalEntryLine, JournalEntry, EntryStatus
from app.models.accounting_period import AccountingPeriod
from app.models.indirect_rate import IndirectRatePool, IndirectRateCalculation, AllocationBase, RateType
import uuid
from datetime import datetime, timezone


async def calculate_account_balances(
    session: AsyncSession,
    organization_id: uuid.UUID,
    period_id: uuid.UUID,
    cost_type: CostType | None = None,
    indirect_pool: IndirectPool | None = None,
) -> Decimal:
    """Sum net debit-credit for matching accounts in a posted journal entry period."""
    query = (
        select(sqlfunc.sum(JournalEntryLine.debit_amount - JournalEntryLine.credit_amount))
        .join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
        .join(ChartOfAccounts, JournalEntryLine.account_id == ChartOfAccounts.id)
        .where(
            JournalEntry.organization_id == organization_id,
            JournalEntry.accounting_period_id == period_id,
            JournalEntry.status == EntryStatus.POSTED,
        )
    )
    if cost_type:
        query = query.where(ChartOfAccounts.cost_type == cost_type)
    if indirect_pool:
        query = query.where(ChartOfAccounts.indirect_pool_assignment == indirect_pool)

    result = await session.execute(query)
    total = result.scalar_one_or_none()
    return total or Decimal("0.00")


async def run_rate_calculation(
    session: AsyncSession,
    organization_id: uuid.UUID,
    pool: IndirectRatePool,
    period: AccountingPeriod,
    rate_type: RateType,
    calculated_by: uuid.UUID,
    provisional_rate: Decimal | None = None,
) -> IndirectRateCalculation:
    """Calculate indirect rate for a pool/period combination."""

    # Determine pool costs
    pool_type_map = {
        "FRINGE": IndirectPool.FRINGE,
        "OVERHEAD": IndirectPool.OVERHEAD,
        "GA": IndirectPool.GA,
    }
    pool_enum = pool_type_map.get(pool.pool_type)
    pool_costs = await calculate_account_balances(
        session, organization_id, period.id,
        cost_type=CostType.INDIRECT,
        indirect_pool=pool_enum,
    )

    # Determine allocation base
    if pool.allocation_base == AllocationBase.DIRECT_LABOR_DOLLARS:
        # Direct labor accounts (5100)
        base_query = (
            select(sqlfunc.sum(JournalEntryLine.debit_amount - JournalEntryLine.credit_amount))
            .join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
            .join(ChartOfAccounts, JournalEntryLine.account_id == ChartOfAccounts.id)
            .where(
                JournalEntry.organization_id == organization_id,
                JournalEntry.accounting_period_id == period.id,
                JournalEntry.status == EntryStatus.POSTED,
                ChartOfAccounts.cost_type == CostType.DIRECT,
                ChartOfAccounts.account_number.like("51%"),
            )
        )
        result = await session.execute(base_query)
        allocation_base = result.scalar_one_or_none() or Decimal("0.00")

    elif pool.allocation_base == AllocationBase.TOTAL_DIRECT_COSTS:
        allocation_base = await calculate_account_balances(
            session, organization_id, period.id,
            cost_type=CostType.DIRECT,
        )

    elif pool.allocation_base == AllocationBase.MODIFIED_TOTAL_DIRECT_COSTS:
        # MTDC = total direct costs minus subcontracts > $700K and ODC > certain thresholds
        # Conservative implementation: total direct minus subcontracts
        total_direct = await calculate_account_balances(
            session, organization_id, period.id, cost_type=CostType.DIRECT,
        )
        sub_query = (
            select(sqlfunc.sum(JournalEntryLine.debit_amount - JournalEntryLine.credit_amount))
            .join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
            .join(ChartOfAccounts, JournalEntryLine.account_id == ChartOfAccounts.id)
            .where(
                JournalEntry.organization_id == organization_id,
                JournalEntry.accounting_period_id == period.id,
                JournalEntry.status == EntryStatus.POSTED,
                ChartOfAccounts.account_number.like("53%"),
            )
        )
        sub_result = await session.execute(sub_query)
        subcontracts = sub_result.scalar_one_or_none() or Decimal("0.00")
        allocation_base = total_direct - subcontracts
    else:
        allocation_base = Decimal("0.00")

    # Avoid division by zero
    if allocation_base <= 0:
        calculated_rate = Decimal("0.000000")
    else:
        calculated_rate = (pool_costs / allocation_base).quantize(Decimal("0.000001"))

    variance = None
    if provisional_rate is not None:
        variance = (calculated_rate - provisional_rate).quantize(Decimal("0.000001"))

    calc = IndirectRateCalculation(
        organization_id=organization_id,
        indirect_rate_pool_id=pool.id,
        accounting_period_id=period.id,
        rate_type=rate_type,
        total_pool_costs=pool_costs,
        total_allocation_base=allocation_base,
        calculated_rate=calculated_rate,
        variance_from_provisional=variance,
        calculated_at=datetime.now(timezone.utc),
        calculated_by=calculated_by,
    )
    session.add(calc)
    await session.flush()
    return calc
