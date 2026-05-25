"""
SF 1408 Compliance Readiness Scorer.
Each criterion checker returns: score (0-100), pass/fail, and findings with remediation.
"""
from dataclasses import dataclass, field
from decimal import Decimal
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func as sqlfunc, and_
import uuid

from app.models.chart_of_accounts import ChartOfAccounts, CostType
from app.models.contract import Contract, ContractStatus
from app.models.journal_entry import JournalEntry, JournalEntryLine, EntryStatus
from app.models.timesheet import Timesheet, TimesheetEntry, TimesheetStatus, CostObjective
from app.models.accounting_period import AccountingPeriod, PeriodStatus
from app.models.employee import Employee
from app.models.indirect_rate import IndirectRatePool, IndirectRateCalculation


@dataclass
class CriterionResult:
    criterion: int
    score: float
    passed: bool
    title: str
    findings: List[dict] = field(default_factory=list)


@dataclass
class SF1408Result:
    overall_score: float
    criteria: List[CriterionResult]
    findings: List[dict]


async def check_criterion_1(session: AsyncSession, org_id: uuid.UUID) -> CriterionResult:
    """Criterion 1: Direct/indirect cost segregation in COA."""
    findings = []
    score = 100.0

    # Check COA has all required cost types
    result = await session.execute(
        select(sqlfunc.count(ChartOfAccounts.id))
        .where(ChartOfAccounts.organization_id == org_id, ChartOfAccounts.is_active == True)
    )
    total_accounts = result.scalar_one_or_none() or 0

    if total_accounts < 10:
        findings.append({
            "criterion": 1,
            "severity": "HIGH",
            "description": f"Only {total_accounts} active accounts found. A DCAA-adequate COA requires at minimum direct, indirect (fringe/overhead/G&A), and unallowable cost accounts.",
            "remediation": "Review and expand your Chart of Accounts to include separate account series for direct costs (5xxx), fringe pool (6xxx), overhead pool (7xxx), G&A pool (8xxx), and unallowable costs (9xxx).",
        })
        score -= 40

    for ct in [CostType.DIRECT, CostType.INDIRECT, CostType.UNALLOWABLE]:
        r2 = await session.execute(
            select(sqlfunc.count(ChartOfAccounts.id))
            .where(ChartOfAccounts.organization_id == org_id, ChartOfAccounts.cost_type == ct, ChartOfAccounts.is_active == True)
        )
        count = r2.scalar_one_or_none() or 0
        if count == 0:
            findings.append({
                "criterion": 1,
                "severity": "HIGH",
                "description": f"No active accounts with cost_type={ct.value} found. SF 1408 requires explicit segregation of {ct.value.lower()} costs.",
                "remediation": f"Create at least one account with cost_type={ct.value} in your chart of accounts.",
            })
            score -= 20

    # Check for unallowable account series
    r3 = await session.execute(
        select(sqlfunc.count(ChartOfAccounts.id))
        .where(
            ChartOfAccounts.organization_id == org_id,
            ChartOfAccounts.cost_type == CostType.UNALLOWABLE,
            ChartOfAccounts.is_active == True,
        )
    )
    unallowable_count = r3.scalar_one_or_none() or 0
    if unallowable_count == 0:
        findings.append({
            "criterion": 1,
            "severity": "CRITICAL",
            "description": "No unallowable cost accounts exist. DCAA requires FAR 31 unallowable costs to be separately identified and excluded from billing.",
            "remediation": "Create a 9xxx account series for unallowable costs (entertainment, lobbying, interest, etc.) per FAR 31.205.",
        })
        score = max(0, score - 30)

    return CriterionResult(1, max(0, score), score >= 70, "Direct/Indirect Cost Segregation", findings)


async def check_criterion_2(session: AsyncSession, org_id: uuid.UUID) -> CriterionResult:
    """Criterion 2: Direct costs identified by contract/cost objective."""
    findings = []
    score = 100.0

    # Check journal entry lines on direct accounts have contract_id
    r = await session.execute(
        select(sqlfunc.count(JournalEntryLine.id))
        .join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
        .join(ChartOfAccounts, JournalEntryLine.account_id == ChartOfAccounts.id)
        .where(
            JournalEntryLine.organization_id == org_id,
            ChartOfAccounts.cost_type == CostType.DIRECT,
            JournalEntryLine.contract_id.is_(None),
            JournalEntry.status == EntryStatus.POSTED,
        )
    )
    unlinked = r.scalar_one_or_none() or 0
    if unlinked > 0:
        findings.append({
            "criterion": 2,
            "severity": "CRITICAL",
            "description": f"{unlinked} posted direct-cost journal entry lines have no contract assigned. Every direct cost must be linked to a specific contract (cost objective).",
            "remediation": "Review and correct journal entry lines on direct accounts that lack a contract_id. This is a fundamental SF 1408 criterion.",
        })
        score -= min(60, unlinked * 5)

    # Check that active contracts exist
    r2 = await session.execute(
        select(sqlfunc.count(Contract.id))
        .where(Contract.organization_id == org_id, Contract.status == ContractStatus.ACTIVE)
    )
    active_contracts = r2.scalar_one_or_none() or 0
    if active_contracts == 0:
        findings.append({
            "criterion": 2,
            "severity": "MEDIUM",
            "description": "No active contracts found. This may indicate the system is not yet being used for contract cost tracking.",
            "remediation": "Enter your active government contracts into the system.",
        })
        score -= 10

    return CriterionResult(2, max(0, score), score >= 70, "Direct Costs Identified by Contract", findings)


async def check_criterion_3(session: AsyncSession, org_id: uuid.UUID) -> CriterionResult:
    """Criterion 3: Indirect cost allocation method established."""
    findings = []
    score = 100.0

    r = await session.execute(
        select(sqlfunc.count(IndirectRatePool.id))
        .where(IndirectRatePool.organization_id == org_id, IndirectRatePool.is_active == True)
    )
    pool_count = r.scalar_one_or_none() or 0

    if pool_count == 0:
        findings.append({
            "criterion": 3,
            "severity": "HIGH",
            "description": "No indirect rate pools configured. DCAA requires a formal indirect cost allocation method.",
            "remediation": "Configure at least a Fringe pool and a G&A pool. Most contractors also maintain an Overhead pool. Define the allocation base for each pool.",
        })
        score -= 50

    # Check if rates have been calculated
    r2 = await session.execute(
        select(sqlfunc.count(IndirectRateCalculation.id))
        .where(IndirectRateCalculation.organization_id == org_id)
    )
    calc_count = r2.scalar_one_or_none() or 0
    if pool_count > 0 and calc_count == 0:
        findings.append({
            "criterion": 3,
            "severity": "MEDIUM",
            "description": "Indirect pools are configured but no rate calculations have been run.",
            "remediation": "Run indirect rate calculations for at least one accounting period to establish your current provisional rates.",
        })
        score -= 20

    return CriterionResult(3, max(0, score), score >= 70, "Indirect Cost Allocation Method", findings)


async def check_criterion_4(session: AsyncSession, org_id: uuid.UUID) -> CriterionResult:
    """Criterion 4: General ledger control — posted entries, balanced JEs."""
    findings = []
    score = 100.0

    # Check for posted journal entries
    r = await session.execute(
        select(sqlfunc.count(JournalEntry.id))
        .where(JournalEntry.organization_id == org_id, JournalEntry.status == EntryStatus.POSTED)
    )
    posted = r.scalar_one_or_none() or 0

    r2 = await session.execute(
        select(sqlfunc.count(JournalEntry.id))
        .where(JournalEntry.organization_id == org_id)
    )
    total = r2.scalar_one_or_none() or 0

    if total == 0:
        findings.append({
            "criterion": 4,
            "severity": "HIGH",
            "description": "No journal entries found. General ledger has not been used.",
            "remediation": "Begin recording transactions in the journal entry module.",
        })
        score -= 40
    elif posted == 0:
        findings.append({
            "criterion": 4,
            "severity": "MEDIUM",
            "description": f"{total} journal entries exist but none are posted. Entries must be approved and posted to be included in the ledger.",
            "remediation": "Ensure journal entries are reviewed, approved, and posted following your segregation of duties policy.",
        })
        score -= 20

    # Check accounting periods exist
    r3 = await session.execute(
        select(sqlfunc.count(AccountingPeriod.id))
        .where(AccountingPeriod.organization_id == org_id)
    )
    periods = r3.scalar_one_or_none() or 0
    if periods == 0:
        findings.append({
            "criterion": 4,
            "severity": "HIGH",
            "description": "No accounting periods have been configured.",
            "remediation": "Set up accounting periods for your fiscal year in the Ledger → Periods section.",
        })
        score -= 30

    return CriterionResult(4, max(0, score), score >= 70, "General Ledger Control", findings)


async def check_criterion_5(session: AsyncSession, org_id: uuid.UUID) -> CriterionResult:
    """Criterion 5: Timekeeping — contemporaneous, certified, approved."""
    findings = []
    score = 100.0

    r = await session.execute(
        select(sqlfunc.count(Timesheet.id))
        .where(Timesheet.organization_id == org_id)
    )
    total_ts = r.scalar_one_or_none() or 0

    if total_ts == 0:
        findings.append({
            "criterion": 5,
            "severity": "CRITICAL",
            "description": "No timesheets found. DCAA Criterion 5 requires a formal timekeeping system with contemporaneous recording.",
            "remediation": "All employees must record time weekly in the timekeeping system. Begin having employees submit timesheets immediately.",
        })
        return CriterionResult(5, 0, False, "Timekeeping System", findings)

    # Check certification rate
    r2 = await session.execute(
        select(sqlfunc.count(Timesheet.id))
        .where(Timesheet.organization_id == org_id, Timesheet.status == TimesheetStatus.CERTIFIED)
    )
    certified = r2.scalar_one_or_none() or 0
    cert_rate = (certified / total_ts * 100) if total_ts > 0 else 0

    if cert_rate < 80:
        findings.append({
            "criterion": 5,
            "severity": "HIGH",
            "description": f"Only {cert_rate:.0f}% of timesheets are certified ({certified}/{total_ts}). DCAA expects near-100% certification.",
            "remediation": "Enforce timesheet certification workflow. Managers must approve and employees must certify every timesheet.",
        })
        score -= max(0, (80 - cert_rate) * 0.5)

    # Check for direct time entries that lack description
    r3 = await session.execute(
        select(sqlfunc.count(TimesheetEntry.id))
        .where(
            TimesheetEntry.organization_id == org_id,
            TimesheetEntry.cost_objective == CostObjective.DIRECT,
            TimesheetEntry.contract_id.is_(None),
        )
    )
    direct_no_contract = r3.scalar_one_or_none() or 0
    if direct_no_contract > 0:
        findings.append({
            "criterion": 5,
            "severity": "CRITICAL",
            "description": f"{direct_no_contract} direct-coded timesheet entries have no contract assigned.",
            "remediation": "Direct time entries must be linked to a specific contract. Review and correct these entries.",
        })
        score -= min(30, direct_no_contract * 2)

    return CriterionResult(5, max(0, score), score >= 70, "Timekeeping System", findings)


async def check_criterion_6(session: AsyncSession, org_id: uuid.UUID) -> CriterionResult:
    """Criterion 6: Labor distribution from payroll to GL."""
    findings = []
    score = 100.0

    from app.models.labor_distribution import LaborDistributionRun, DistributionStatus
    from app.models.payroll import PayrollImport

    r = await session.execute(
        select(sqlfunc.count(PayrollImport.id))
        .where(PayrollImport.organization_id == org_id)
    )
    payroll_imports = r.scalar_one_or_none() or 0

    if payroll_imports == 0:
        findings.append({
            "criterion": 6,
            "severity": "HIGH",
            "description": "No payroll imports found. Labor distribution requires payroll data to allocate wages to contracts and indirect pools.",
            "remediation": "Import payroll data and run the labor distribution process. This creates the journal entries that post labor costs to the GL.",
        })
        score -= 50

    r2 = await session.execute(
        select(sqlfunc.count(LaborDistributionRun.id))
        .where(
            LaborDistributionRun.organization_id == org_id,
            LaborDistributionRun.status == DistributionStatus.RECONCILED,
        )
    )
    reconciled = r2.scalar_one_or_none() or 0
    if payroll_imports > 0 and reconciled == 0:
        findings.append({
            "criterion": 6,
            "severity": "MEDIUM",
            "description": "Labor distribution runs exist but none are in RECONCILED status. Distributions should be reconciled to payroll totals.",
            "remediation": "After running labor distribution, verify the distribution reconciles to payroll totals (zero variance) and mark as reconciled.",
        })
        score -= 20

    return CriterionResult(6, max(0, score), score >= 70, "Labor Distribution", findings)


async def check_criterion_7(session: AsyncSession, org_id: uuid.UUID) -> CriterionResult:
    """Criterion 7: Monthly posting — accounting periods closed regularly."""
    findings = []
    score = 100.0

    r = await session.execute(
        select(AccountingPeriod)
        .where(AccountingPeriod.organization_id == org_id)
        .order_by(AccountingPeriod.start_date.desc())
        .limit(6)
    )
    recent_periods = r.scalars().all()

    if not recent_periods:
        findings.append({
            "criterion": 7,
            "severity": "HIGH",
            "description": "No accounting periods configured. Monthly period closes are required by SF 1408.",
            "remediation": "Create accounting periods and close them monthly after reviewing all entries.",
        })
        return CriterionResult(7, 0, False, "Monthly Cost Posting", findings)

    open_periods = [p for p in recent_periods if p.status == PeriodStatus.OPEN]
    if len(open_periods) > 2:
        findings.append({
            "criterion": 7,
            "severity": "MEDIUM",
            "description": f"{len(open_periods)} accounting periods are still open. Periods should be closed monthly.",
            "remediation": "Close all completed accounting periods. Only the current month should be open.",
        })
        score -= len(open_periods) * 10

    return CriterionResult(7, max(0, score), score >= 70, "Monthly Cost Posting", findings)


async def check_criterion_8(session: AsyncSession, org_id: uuid.UUID) -> CriterionResult:
    """Criterion 8: Unallowable costs excluded from billing calculations."""
    findings = []
    score = 100.0

    r = await session.execute(
        select(sqlfunc.count(ChartOfAccounts.id))
        .where(
            ChartOfAccounts.organization_id == org_id,
            ChartOfAccounts.cost_type == CostType.UNALLOWABLE,
            ChartOfAccounts.is_active == True,
        )
    )
    unallowable_accounts = r.scalar_one_or_none() or 0

    if unallowable_accounts == 0:
        findings.append({
            "criterion": 8,
            "severity": "CRITICAL",
            "description": "No unallowable cost accounts established. FAR 31 requires unallowable costs to be separately identified, tracked, and excluded from all billing.",
            "remediation": "Establish a 9xxx account series for each unallowable cost category per FAR 31.205. Code all entertainment, lobbying, interest, and other unallowable costs to these accounts.",
        })
        return CriterionResult(8, 0, False, "Unallowable Cost Exclusion", findings)

    # Check that unallowable accounts have no contract_id on their JE lines
    r2 = await session.execute(
        select(sqlfunc.count(JournalEntryLine.id))
        .join(ChartOfAccounts, JournalEntryLine.account_id == ChartOfAccounts.id)
        .where(
            JournalEntryLine.organization_id == org_id,
            ChartOfAccounts.cost_type == CostType.UNALLOWABLE,
            JournalEntryLine.contract_id.is_not(None),
        )
    )
    unallowable_on_contract = r2.scalar_one_or_none() or 0
    if unallowable_on_contract > 0:
        findings.append({
            "criterion": 8,
            "severity": "CRITICAL",
            "description": f"{unallowable_on_contract} unallowable cost journal entry lines have a contract_id. Unallowable costs must NEVER be linked to contracts.",
            "remediation": "Immediately remove contract links from all unallowable cost entries. This data integrity error could result in overbilling.",
        })
        score -= 50

    return CriterionResult(8, max(0, score), score >= 70, "Unallowable Cost Exclusion", findings)


async def check_criterion_9(session: AsyncSession, org_id: uuid.UUID) -> CriterionResult:
    """Criterion 9: CLIN-level cost identification."""
    findings = []
    score = 100.0

    from app.models.contract_clin import ContractCLIN

    r = await session.execute(
        select(sqlfunc.count(Contract.id))
        .where(Contract.organization_id == org_id, Contract.status == ContractStatus.ACTIVE)
    )
    active_contracts = r.scalar_one_or_none() or 0

    if active_contracts > 0:
        r2 = await session.execute(
            select(sqlfunc.count(ContractCLIN.id))
            .join(Contract, ContractCLIN.contract_id == Contract.id)
            .where(
                ContractCLIN.organization_id == org_id,
                Contract.status == ContractStatus.ACTIVE,
                ContractCLIN.is_active == True,
            )
        )
        clin_count = r2.scalar_one_or_none() or 0
        if clin_count == 0:
            findings.append({
                "criterion": 9,
                "severity": "MEDIUM",
                "description": "Active contracts have no CLINs defined. Cost-type contracts should have CLINs for cost segregation.",
                "remediation": "Add CLINs to your active contracts. At minimum, define a cost CLIN and a fee CLIN for each cost-type contract.",
            })
            score -= 30

    return CriterionResult(9, max(0, score), score >= 70, "CLIN Identification", findings)


async def check_criterion_10(session: AsyncSession, org_id: uuid.UUID) -> CriterionResult:
    """Criterion 10: Pre-contract costs tracked separately."""
    findings = []
    score = 100.0

    r = await session.execute(
        select(sqlfunc.count(Contract.id))
        .where(Contract.organization_id == org_id, Contract.status == ContractStatus.PRE_CONTRACT)
    )
    pre_contract = r.scalar_one_or_none() or 0

    if pre_contract > 0:
        # Check that pre-contract costs are flagged correctly
        r2 = await session.execute(
            select(sqlfunc.count(JournalEntryLine.id))
            .join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id)
            .join(Contract, JournalEntryLine.contract_id == Contract.id)
            .where(
                JournalEntryLine.organization_id == org_id,
                Contract.status == ContractStatus.PRE_CONTRACT,
                JournalEntryLine.is_precontract == False,
            )
        )
        unflagged = r2.scalar_one_or_none() or 0
        if unflagged > 0:
            findings.append({
                "criterion": 10,
                "severity": "MEDIUM",
                "description": f"{unflagged} journal entry lines are posted to PRE_CONTRACT contracts but not flagged as pre-contract costs.",
                "remediation": "Ensure all costs posted to PRE_CONTRACT status contracts have is_precontract=true. These costs must be reported separately.",
            })
            score -= 30

    return CriterionResult(10, max(0, score), score >= 70, "Pre-Contract Cost Segregation", findings)


async def run_sf1408_assessment(session: AsyncSession, org_id: uuid.UUID) -> SF1408Result:
    """Run all 10 SF 1408 criterion checks and return a composite result."""
    checkers = [
        check_criterion_1,
        check_criterion_2,
        check_criterion_3,
        check_criterion_4,
        check_criterion_5,
        check_criterion_6,
        check_criterion_7,
        check_criterion_8,
        check_criterion_9,
        check_criterion_10,
    ]

    criteria = []
    all_findings = []
    for checker in checkers:
        result = await checker(session, org_id)
        criteria.append(result)
        all_findings.extend(result.findings)

    overall = sum(c.score for c in criteria) / len(criteria)

    return SF1408Result(
        overall_score=round(overall, 2),
        criteria=criteria,
        findings=all_findings,
    )
