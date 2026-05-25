"""
FAR 31.205 Unallowable Cost Categories — pre-loaded reference data.
These are loaded once at database initialization, not per-organization.
"""

FAR31_UNALLOWABLE_CODES = [
    {
        "far_citation": "FAR 31.205-1",
        "category_name": "Public Relations and Advertising Costs",
        "description": "Costs of advertising with the primary purpose of stimulating the sale of products or services, or any public relations costs not required by contract.",
        "is_always_unallowable": False,
        "conditions": "Unallowable except when costs are: (1) required by the contract; (2) for communicating with the public regarding contractor performance on a contract; (3) necessary to recruit employees; or (4) required to comply with environmental laws. Promotional materials, trade show costs not tied to a specific contract requirement are typically unallowable.",
        "account_number_suggestion": "9400",
    },
    {
        "far_citation": "FAR 31.205-3",
        "category_name": "Bad Debts",
        "description": "Losses arising from uncollectible accounts and related collection and legal costs.",
        "is_always_unallowable": True,
        "conditions": None,
        "account_number_suggestion": "9800",
    },
    {
        "far_citation": "FAR 31.205-6(p)",
        "category_name": "Executive Compensation — Excess Over Benchmark",
        "description": "Compensation paid to senior executives in excess of the benchmark amount established by the Office of Federal Procurement Policy (OFPP) under 41 U.S.C. 1127.",
        "is_always_unallowable": True,
        "conditions": "The unallowable portion is compensation above the OFPP-published benchmark for the five most highly compensated employees in management positions at each home office and each segment.",
        "account_number_suggestion": "9600",
    },
    {
        "far_citation": "FAR 31.205-8",
        "category_name": "Contributions and Donations",
        "description": "Contributions or donations, including cash, property, and services, to charitable and other organizations.",
        "is_always_unallowable": True,
        "conditions": None,
        "account_number_suggestion": "9000",
    },
    {
        "far_citation": "FAR 31.205-11",
        "category_name": "Depreciation — Special Limitations",
        "description": "Depreciation on assets used in contract performance, with specific limitations on method changes, gain on disposal, and assets donated or acquired at nominal cost.",
        "is_always_unallowable": False,
        "conditions": "Depreciation itself is generally allowable, but: (1) depreciation claimed above net book value at date of award is unallowable; (2) gains from disposal of property must reduce contract costs; (3) depreciation on idle facilities is unallowable; (4) amounts deducted for tax purposes that exceed book depreciation may create unallowable cost.",
        "account_number_suggestion": "9000",
    },
    {
        "far_citation": "FAR 31.205-13",
        "category_name": "Employee Morale, Health, Welfare — Partial",
        "description": "Costs of employee morale, health, welfare, food service, and dormitory activities — partially allowable.",
        "is_always_unallowable": False,
        "conditions": "Allowable if costs are reasonable and equitably distributed. Entertainment-related portions (alcohol, tickets to events, etc.) are unallowable. Subsidized food service costs that are part of a contractor-operated cafeteria may be allowable.",
        "account_number_suggestion": "9100",
    },
    {
        "far_citation": "FAR 31.205-14",
        "category_name": "Entertainment Costs",
        "description": "Costs of amusement, diversion, social activities, and related costs such as meals, lodging, rentals, transportation, and gratuities incidental to entertainment.",
        "is_always_unallowable": True,
        "conditions": None,
        "account_number_suggestion": "9100",
    },
    {
        "far_citation": "FAR 31.205-15",
        "category_name": "Fines, Penalties, and Mischarging Costs",
        "description": "Costs of fines and penalties resulting from violations of, or failure to comply with Federal, State, local, or foreign laws and regulations.",
        "is_always_unallowable": True,
        "conditions": None,
        "account_number_suggestion": "9300",
    },
    {
        "far_citation": "FAR 31.205-20",
        "category_name": "Interest and Other Financial Costs",
        "description": "Interest on borrowings, bond discounts, costs of financing and refinancing operations, and costs related to time-value of money.",
        "is_always_unallowable": True,
        "conditions": None,
        "account_number_suggestion": "9700",
    },
    {
        "far_citation": "FAR 31.205-22",
        "category_name": "Lobbying and Political Activity Costs",
        "description": "Costs associated with attempts to influence the outcomes of any Federal, State, or local election, referenda, initiative, or similar procedure.",
        "is_always_unallowable": True,
        "conditions": "Includes costs of preparing, distributing, or using propaganda, costs for political campaigns, and costs of lobbying Congress or state legislatures. Also includes membership dues to organizations that engage in lobbying, to the extent those dues finance lobbying.",
        "account_number_suggestion": "9200",
    },
    {
        "far_citation": "FAR 31.205-27",
        "category_name": "Organization Costs",
        "description": "Expenditures in connection with planning or executing the organization or reorganization of the corporate structure, including mergers and acquisitions.",
        "is_always_unallowable": True,
        "conditions": None,
        "account_number_suggestion": "9000",
    },
    {
        "far_citation": "FAR 31.205-33",
        "category_name": "Professional and Consultant Service Costs — Certain",
        "description": "Costs of professional and consultant services rendered by individuals or organizations not a part of the contractor's organization.",
        "is_always_unallowable": False,
        "conditions": "Generally allowable if reasonable, allocable, and supported by executed agreements and records of services rendered. Unallowable if: services are provided under contingency arrangements based on contract award; services are related to unallowable activities (lobbying, entertainment); or documentation of services is inadequate.",
        "account_number_suggestion": "9000",
    },
    {
        "far_citation": "FAR 31.205-34",
        "category_name": "Recruitment Costs — Certain Limits",
        "description": "Costs of recruiting employees, including advertising, employment agency fees, travel, and relocation costs.",
        "is_always_unallowable": False,
        "conditions": "Allowable when reasonable; unallowable portions include: excessive relocation costs above IRS limits, costs incurred to recruit executive-level employees where compensation exceeds OFPP cap, and costs of employment agencies charging contingency fees not tied to actual placement.",
        "account_number_suggestion": "9000",
    },
    {
        "far_citation": "FAR 31.205-41",
        "category_name": "Taxes — Certain",
        "description": "Federal income taxes, state income taxes, and excess profits taxes are unallowable.",
        "is_always_unallowable": False,
        "conditions": "Federal income taxes are always unallowable. State and local income taxes are unallowable. FICA, FUTA, SUTA (employer portions) are allowable as fringe costs. Property taxes may be allowable. Value-added taxes in international contracts may be allowable per contract terms.",
        "account_number_suggestion": "9000",
    },
    {
        "far_citation": "FAR 31.205-47",
        "category_name": "Legal Costs — Certain",
        "description": "Costs incurred in connection with certain legal proceedings including those brought by the government against the contractor.",
        "is_always_unallowable": False,
        "conditions": "Unallowable when: (1) the proceeding is brought by a government entity and the contractor is found liable or pleads guilty; (2) the proceeding results in a finding of fraud; (3) costs are for a proceeding where the contractor was found to have violated federal or state law. Routine commercial legal work is generally allowable.",
        "account_number_suggestion": "9000",
    },
    {
        "far_citation": "FAR 31.205-51",
        "category_name": "Alcoholic Beverages",
        "description": "Costs of alcoholic beverages are unallowable.",
        "is_always_unallowable": True,
        "conditions": None,
        "account_number_suggestion": "9500",
    },
]


async def seed_far31_codes(session) -> None:
    """
    Seed FAR 31.205 unallowable codes into the reference table.
    Safe to call multiple times — skips if already seeded.
    """
    from app.models.far31 import FAR31UnallowableCode
    from sqlalchemy import select

    result = await session.execute(select(FAR31UnallowableCode).limit(1))
    if result.scalar_one_or_none() is not None:
        return  # Already seeded

    for code_data in FAR31_UNALLOWABLE_CODES:
        code = FAR31UnallowableCode(**code_data)
        session.add(code)

    await session.flush()
