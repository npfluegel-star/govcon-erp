"""
Standard Government Contractor Chart of Accounts.
Seeded automatically on first organization creation.
"""
from typing import List, Dict, Any

STANDARD_GOVCON_COA: List[Dict[str, Any]] = [
    # ── Direct Costs (5xxx) ──────────────────────────────────────────────────
    {"account_number": "5000", "account_name": "Direct Costs", "account_type": "EXPENSE", "cost_type": "DIRECT", "description": "Parent: all direct costs"},
    {"account_number": "5100", "account_name": "Direct Labor", "account_type": "EXPENSE", "cost_type": "DIRECT", "parent_number": "5000", "description": "Direct labor charged to contracts"},
    {"account_number": "5200", "account_name": "Direct Materials", "account_type": "EXPENSE", "cost_type": "DIRECT", "parent_number": "5000", "description": "Materials directly attributable to contracts"},
    {"account_number": "5300", "account_name": "Direct Subcontractors", "account_type": "EXPENSE", "cost_type": "DIRECT", "parent_number": "5000", "description": "Subcontractor costs billed directly to contracts"},
    {"account_number": "5400", "account_name": "Direct Travel", "account_type": "EXPENSE", "cost_type": "DIRECT", "parent_number": "5000", "description": "FAR-allowable travel directly attributable to contracts"},
    {"account_number": "5500", "account_name": "Other Direct Costs (ODCs)", "account_type": "EXPENSE", "cost_type": "DIRECT", "parent_number": "5000", "description": "Miscellaneous allowable direct costs"},

    # ── Fringe Benefits Pool (6xxx) ──────────────────────────────────────────
    {"account_number": "6000", "account_name": "Fringe Benefits Pool", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "FRINGE", "description": "Parent: fringe benefit pool costs"},
    {"account_number": "6100", "account_name": "FICA — Employer Portion", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "FRINGE", "parent_number": "6000", "description": "Employer Social Security and Medicare taxes"},
    {"account_number": "6200", "account_name": "FUTA / SUTA", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "FRINGE", "parent_number": "6000", "description": "Federal and state unemployment taxes — employer portion"},
    {"account_number": "6300", "account_name": "Health Insurance — Employer", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "FRINGE", "parent_number": "6000", "description": "Employer-paid health insurance premiums"},
    {"account_number": "6400", "account_name": "Dental & Vision — Employer", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "FRINGE", "parent_number": "6000", "description": "Employer-paid dental and vision premiums"},
    {"account_number": "6500", "account_name": "401(k) Employer Match", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "FRINGE", "parent_number": "6000", "description": "Employer retirement contribution match"},
    {"account_number": "6600", "account_name": "Workers Compensation Insurance", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "FRINGE", "parent_number": "6000", "description": "Workers compensation premiums"},
    {"account_number": "6700", "account_name": "PTO / Sick Leave Accrual", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "FRINGE", "parent_number": "6000", "description": "Accrued paid time off and sick leave"},

    # ── Overhead Pool (7xxx) ─────────────────────────────────────────────────
    {"account_number": "7000", "account_name": "Overhead Pool", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "OVERHEAD", "description": "Parent: overhead pool costs"},
    {"account_number": "7100", "account_name": "Indirect Labor — Non-Billable", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "OVERHEAD", "parent_number": "7000", "description": "Labor not chargeable to a specific contract"},
    {"account_number": "7200", "account_name": "Facilities / Rent", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "OVERHEAD", "parent_number": "7000", "description": "Office rent and facility costs"},
    {"account_number": "7300", "account_name": "Utilities", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "OVERHEAD", "parent_number": "7000", "description": "Electric, gas, water, internet"},
    {"account_number": "7400", "account_name": "Equipment Depreciation", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "OVERHEAD", "parent_number": "7000", "description": "Depreciation on equipment allocated to overhead"},
    {"account_number": "7500", "account_name": "Software & Subscriptions", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "OVERHEAD", "parent_number": "7000", "description": "Software licenses and SaaS subscriptions"},
    {"account_number": "7600", "account_name": "Training & Education", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "OVERHEAD", "parent_number": "7000", "description": "Employee training and professional development"},
    {"account_number": "7700", "account_name": "Recruiting", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "OVERHEAD", "parent_number": "7000", "description": "Recruiting and hiring costs"},

    # ── G&A Pool (8xxx) ──────────────────────────────────────────────────────
    {"account_number": "8000", "account_name": "G&A Pool", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "GA", "description": "Parent: general and administrative pool costs"},
    {"account_number": "8100", "account_name": "Executive / Management Labor", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "GA", "parent_number": "8000", "description": "Senior management and executive compensation in G&A"},
    {"account_number": "8200", "account_name": "Legal & Accounting", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "GA", "parent_number": "8000", "description": "External legal, audit, and accounting fees"},
    {"account_number": "8300", "account_name": "Insurance — GL / E&O", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "GA", "parent_number": "8000", "description": "General liability and errors & omissions insurance"},
    {"account_number": "8400", "account_name": "Marketing & Business Development", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "GA", "parent_number": "8000", "description": "Allowable marketing and BD costs (FAR 31.205-1 compliant)"},
    {"account_number": "8500", "account_name": "Office Supplies", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "GA", "parent_number": "8000", "description": "General office supplies"},
    {"account_number": "8600", "account_name": "Bid & Proposal Costs (B&P)", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "GA", "parent_number": "8000", "description": "Allowable costs of preparing bids and proposals (FAR 31.205-18)"},
    {"account_number": "8700", "account_name": "IR&D — Independent Research & Development", "account_type": "EXPENSE", "cost_type": "INDIRECT", "indirect_pool_assignment": "GA", "parent_number": "8000", "description": "IR&D within DCAA negotiated limits (FAR 31.205-18)"},

    # ── Unallowable Costs (9xxx) — tracked, never billed ────────────────────
    {"account_number": "9000", "account_name": "Unallowable Costs", "account_type": "EXPENSE", "cost_type": "UNALLOWABLE", "description": "Parent: FAR 31 unallowable costs — tracked for segregation, never billed"},
    {"account_number": "9100", "account_name": "Entertainment & Meals (Unallowable)", "account_type": "EXPENSE", "cost_type": "UNALLOWABLE", "parent_number": "9000", "description": "FAR 31.205-14: entertainment costs are expressly unallowable"},
    {"account_number": "9200", "account_name": "Lobbying Costs (Unallowable)", "account_type": "EXPENSE", "cost_type": "UNALLOWABLE", "parent_number": "9000", "description": "FAR 31.205-22: costs associated with lobbying activities"},
    {"account_number": "9300", "account_name": "Fines & Penalties (Unallowable)", "account_type": "EXPENSE", "cost_type": "UNALLOWABLE", "parent_number": "9000", "description": "FAR 31.205-15: fines, penalties, and mischarging costs"},
    {"account_number": "9400", "account_name": "Advertising — Unallowable Portion", "account_type": "EXPENSE", "cost_type": "UNALLOWABLE", "parent_number": "9000", "description": "FAR 31.205-1: public relations/advertising costs that are unallowable"},
    {"account_number": "9500", "account_name": "Alcoholic Beverages (Unallowable)", "account_type": "EXPENSE", "cost_type": "UNALLOWABLE", "parent_number": "9000", "description": "FAR 31.205-51: cost of alcoholic beverages is unallowable"},
    {"account_number": "9600", "account_name": "Executive Compensation — Excess (Unallowable)", "account_type": "EXPENSE", "cost_type": "UNALLOWABLE", "parent_number": "9000", "description": "FAR 31.205-6(p): executive compensation above allowable cap"},
    {"account_number": "9700", "account_name": "Interest Expense (Unallowable)", "account_type": "EXPENSE", "cost_type": "UNALLOWABLE", "parent_number": "9000", "description": "FAR 31.205-20: interest on borrowed capital and financing charges"},
    {"account_number": "9800", "account_name": "Bad Debt Expense (Unallowable)", "account_type": "EXPENSE", "cost_type": "UNALLOWABLE", "parent_number": "9000", "description": "FAR 31.205-3: bad debts including losses on uncollectable receivables"},

    # ── Balance Sheet Accounts ───────────────────────────────────────────────
    {"account_number": "1000", "account_name": "Current Assets", "account_type": "ASSET", "cost_type": "GENERAL", "description": "Parent: current assets"},
    {"account_number": "1100", "account_name": "Cash & Cash Equivalents", "account_type": "ASSET", "cost_type": "GENERAL", "parent_number": "1000", "description": "Checking, savings, and money market accounts"},
    {"account_number": "1200", "account_name": "Accounts Receivable — Billed", "account_type": "ASSET", "cost_type": "GENERAL", "parent_number": "1000", "description": "Invoiced amounts due from government customers"},
    {"account_number": "1210", "account_name": "Accounts Receivable — Unbilled", "account_type": "ASSET", "cost_type": "GENERAL", "parent_number": "1000", "description": "Costs incurred but not yet invoiced (WIP)"},
    {"account_number": "1300", "account_name": "Prepaid Expenses", "account_type": "ASSET", "cost_type": "GENERAL", "parent_number": "1000", "description": "Prepaid insurance, rent, subscriptions"},
    {"account_number": "1500", "account_name": "Fixed Assets", "account_type": "ASSET", "cost_type": "GENERAL", "description": "Parent: fixed assets"},
    {"account_number": "1510", "account_name": "Equipment", "account_type": "ASSET", "cost_type": "GENERAL", "parent_number": "1500", "description": "Equipment and machinery at cost"},
    {"account_number": "1520", "account_name": "Accumulated Depreciation — Equipment", "account_type": "ASSET", "cost_type": "GENERAL", "parent_number": "1500", "description": "Contra-asset: accumulated depreciation"},
    {"account_number": "2000", "account_name": "Current Liabilities", "account_type": "LIABILITY", "cost_type": "GENERAL", "description": "Parent: current liabilities"},
    {"account_number": "2100", "account_name": "Accounts Payable", "account_type": "LIABILITY", "cost_type": "GENERAL", "parent_number": "2000", "description": "Amounts owed to vendors"},
    {"account_number": "2200", "account_name": "Accrued Payroll", "account_type": "LIABILITY", "cost_type": "GENERAL", "parent_number": "2000", "description": "Wages earned but not yet paid"},
    {"account_number": "2300", "account_name": "Accrued Fringe Benefits", "account_type": "LIABILITY", "cost_type": "GENERAL", "parent_number": "2000", "description": "Benefits accrued but not yet paid"},
    {"account_number": "2400", "account_name": "Deferred Revenue", "account_type": "LIABILITY", "cost_type": "GENERAL", "parent_number": "2000", "description": "Billings in excess of costs incurred"},
    {"account_number": "3000", "account_name": "Equity", "account_type": "EQUITY", "cost_type": "GENERAL", "description": "Parent: stockholders equity / members equity"},
    {"account_number": "3100", "account_name": "Retained Earnings", "account_type": "EQUITY", "cost_type": "GENERAL", "parent_number": "3000", "description": "Accumulated earnings retained in the business"},
    {"account_number": "3200", "account_name": "Current Year Net Income", "account_type": "EQUITY", "cost_type": "GENERAL", "parent_number": "3000", "description": "Current period earnings (closed to retained earnings at year end)"},
    {"account_number": "4000", "account_name": "Revenue", "account_type": "REVENUE", "cost_type": "GENERAL", "description": "Parent: contract revenue"},
    {"account_number": "4100", "account_name": "Contract Revenue — Cost-Type", "account_type": "REVENUE", "cost_type": "GENERAL", "parent_number": "4000", "description": "Revenue recognized on CPFF, CPAF, T&M contracts"},
    {"account_number": "4200", "account_name": "Contract Revenue — Fixed Price", "account_type": "REVENUE", "cost_type": "GENERAL", "parent_number": "4000", "description": "Revenue recognized on FFP contracts"},
    {"account_number": "4300", "account_name": "SBIR / STTR Revenue", "account_type": "REVENUE", "cost_type": "GENERAL", "parent_number": "4000", "description": "SBIR/STTR grant and contract revenue"},
]


async def seed_govcon_coa(session, organization_id: str) -> None:
    """
    Seed the standard govcon COA for a new organization.
    Must be called within an active async session.
    """
    from app.models.chart_of_accounts import ChartOfAccounts
    from sqlalchemy import select
    import uuid

    # Build a map of account_number -> id for parent resolution
    number_to_id: dict[str, uuid.UUID] = {}

    # First pass: create all accounts without parent resolution
    for entry in STANDARD_GOVCON_COA:
        account = ChartOfAccounts(
            organization_id=organization_id,
            account_number=entry["account_number"],
            account_name=entry["account_name"],
            account_type=entry["account_type"],
            cost_type=entry["cost_type"],
            indirect_pool_assignment=entry.get("indirect_pool_assignment"),
            description=entry.get("description"),
        )
        session.add(account)
        await session.flush()
        number_to_id[entry["account_number"]] = account.id

    # Second pass: wire parent_account_id
    result = await session.execute(
        select(ChartOfAccounts).where(ChartOfAccounts.organization_id == organization_id)
    )
    accounts = result.scalars().all()
    account_by_number = {a.account_number: a for a in accounts}

    for entry in STANDARD_GOVCON_COA:
        if "parent_number" in entry:
            child = account_by_number.get(entry["account_number"])
            parent = account_by_number.get(entry["parent_number"])
            if child and parent:
                child.parent_account_id = parent.id

    await session.flush()
