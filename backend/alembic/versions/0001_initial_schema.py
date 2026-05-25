"""initial schema — all govcon erp tables

Revision ID: 0001
Revises:
Create Date: 2025-01-01 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── organizations ─────────────────────────────────────────────────────────
    op.create_table(
        "organizations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("name", sa.String(300), nullable=False),
        sa.Column("cage_code", sa.String(10)),
        sa.Column("duns_uei", sa.String(50)),
        sa.Column("fiscal_year_start_month", sa.Integer, nullable=False, server_default="1"),
        sa.Column("address_line1", sa.String(300)),
        sa.Column("address_line2", sa.String(300)),
        sa.Column("city", sa.String(100)),
        sa.Column("state", sa.String(2)),
        sa.Column("zip", sa.String(10)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── users ────────────────────────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("email", sa.String(300), nullable=False, unique=True, index=True),
        sa.Column("hashed_password", sa.String(500), nullable=False),
        sa.Column("first_name", sa.String(100), nullable=False),
        sa.Column("last_name", sa.String(100), nullable=False),
        sa.Column("role", sa.String(30), nullable=False, server_default="EMPLOYEE"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("last_login", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── employees ────────────────────────────────────────────────────────────
    op.create_table(
        "employees",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("employee_number", sa.String(50), nullable=False),
        sa.Column("first_name", sa.String(100), nullable=False),
        sa.Column("last_name", sa.String(100), nullable=False),
        sa.Column("labor_category", sa.String(40), nullable=False, server_default="OTHER"),
        sa.Column("employment_type", sa.String(20), nullable=False, server_default="FULL_TIME"),
        sa.Column("hire_date", sa.Date, nullable=False),
        sa.Column("termination_date", sa.Date),
        sa.Column("standard_hours_per_week", sa.Numeric(5, 2), nullable=False, server_default="40"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.UniqueConstraint("organization_id", "employee_number", name="uq_employee_number_per_org"),
    )

    # ── chart_of_accounts ────────────────────────────────────────────────────
    op.create_table(
        "chart_of_accounts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("account_number", sa.String(20), nullable=False),
        sa.Column("account_name", sa.String(200), nullable=False),
        sa.Column("account_type", sa.String(20), nullable=False),
        sa.Column("cost_type", sa.String(20), nullable=False),
        sa.Column("indirect_pool_assignment", sa.String(20)),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("parent_account_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("chart_of_accounts.id")),
        sa.Column("description", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.UniqueConstraint("organization_id", "account_number", name="uq_account_number_per_org"),
    )

    # ── contracts ────────────────────────────────────────────────────────────
    op.create_table(
        "contracts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("contract_number", sa.String(100), nullable=False),
        sa.Column("contract_title", sa.String(300)),
        sa.Column("awarding_agency", sa.String(200)),
        sa.Column("contracting_officer_name", sa.String(200)),
        sa.Column("contracting_officer_email", sa.String(200)),
        sa.Column("contract_type", sa.String(20), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="PROSPECT"),
        sa.Column("period_of_performance_start", sa.Date),
        sa.Column("period_of_performance_end", sa.Date),
        sa.Column("total_obligated_amount", sa.Numeric(15, 2)),
        sa.Column("ceiling_amount", sa.Numeric(15, 2)),
        sa.Column("funded_amount", sa.Numeric(15, 2)),
        sa.Column("description", sa.Text),
        sa.Column("notes", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── contract_clins ───────────────────────────────────────────────────────
    op.create_table(
        "contract_clins",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("contract_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("contracts.id"), nullable=False),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("clin_number", sa.String(50), nullable=False),
        sa.Column("clin_title", sa.String(300)),
        sa.Column("clin_type", sa.String(20), nullable=False),
        sa.Column("funded_amount", sa.Numeric(15, 2)),
        sa.Column("ceiling_amount", sa.Numeric(15, 2)),
        sa.Column("unit_of_measure", sa.String(50)),
        sa.Column("quantity", sa.Numeric(10, 2)),
        sa.Column("unit_price", sa.Numeric(10, 4)),
        sa.Column("period_of_performance_start", sa.Date),
        sa.Column("period_of_performance_end", sa.Date),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── accounting_periods ───────────────────────────────────────────────────
    op.create_table(
        "accounting_periods",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("period_name", sa.String(20), nullable=False),
        sa.Column("fiscal_year", sa.Integer, nullable=False),
        sa.Column("period_number", sa.Integer, nullable=False),
        sa.Column("start_date", sa.Date, nullable=False),
        sa.Column("end_date", sa.Date, nullable=False),
        sa.Column("status", sa.String(10), nullable=False, server_default="OPEN"),
        sa.Column("closed_at", sa.DateTime(timezone=True)),
        sa.Column("closed_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── journal_entries ──────────────────────────────────────────────────────
    op.create_table(
        "journal_entries",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("accounting_period_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("accounting_periods.id"), nullable=False),
        sa.Column("entry_number", sa.String(50), nullable=False, index=True),
        sa.Column("entry_date", sa.Date, nullable=False),
        sa.Column("description", sa.String(500), nullable=False),
        sa.Column("entry_type", sa.String(30), nullable=False, server_default="STANDARD"),
        sa.Column("status", sa.String(20), nullable=False, server_default="DRAFT"),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("approved_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("approved_at", sa.DateTime(timezone=True)),
        sa.Column("posted_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("posted_at", sa.DateTime(timezone=True)),
        sa.Column("reference_type", sa.String(50)),
        sa.Column("reference_id", postgresql.UUID(as_uuid=True)),
        sa.Column("notes", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── journal_entry_lines ──────────────────────────────────────────────────
    op.create_table(
        "journal_entry_lines",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("journal_entry_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("journal_entries.id"), nullable=False),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("line_number", sa.Integer, nullable=False),
        sa.Column("account_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("chart_of_accounts.id"), nullable=False),
        sa.Column("contract_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("contracts.id")),
        sa.Column("clin_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("contract_clins.id")),
        sa.Column("debit_amount", sa.Numeric(15, 2), nullable=False, server_default="0"),
        sa.Column("credit_amount", sa.Numeric(15, 2), nullable=False, server_default="0"),
        sa.Column("description", sa.String(300)),
        sa.Column("is_precontract", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("debit_amount >= 0", name="ck_debit_non_negative"),
        sa.CheckConstraint("credit_amount >= 0", name="ck_credit_non_negative"),
        sa.CheckConstraint(
            "(debit_amount > 0 AND credit_amount = 0) OR (credit_amount > 0 AND debit_amount = 0)",
            name="ck_debit_xor_credit",
        ),
    )

    # ── timesheets ───────────────────────────────────────────────────────────
    op.create_table(
        "timesheets",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("employee_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("employees.id"), nullable=False),
        sa.Column("week_start_date", sa.Date, nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="DRAFT"),
        sa.Column("submitted_at", sa.DateTime(timezone=True)),
        sa.Column("submitted_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("approved_at", sa.DateTime(timezone=True)),
        sa.Column("approved_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("rejected_at", sa.DateTime(timezone=True)),
        sa.Column("rejected_reason", sa.Text),
        sa.Column("employee_certification_signature", sa.String(500)),
        sa.Column("employee_certified_at", sa.DateTime(timezone=True)),
        sa.Column("supervisor_certification_signature", sa.String(500)),
        sa.Column("supervisor_certified_at", sa.DateTime(timezone=True)),
        sa.Column("total_hours", sa.Numeric(6, 2), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── timesheet_entries ─────────────────────────────────────────────────────
    op.create_table(
        "timesheet_entries",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("timesheet_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("timesheets.id"), nullable=False),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("employee_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("employees.id"), nullable=False),
        sa.Column("work_date", sa.Date, nullable=False),
        sa.Column("contract_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("contracts.id")),
        sa.Column("clin_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("contract_clins.id")),
        sa.Column("labor_category", sa.String(40), nullable=False),
        sa.Column("cost_objective", sa.String(30), nullable=False),
        sa.Column("hours", sa.Numeric(4, 2), nullable=False),
        sa.Column("description", sa.Text),
        sa.Column("is_correcting_entry", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("original_entry_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("timesheet_entries.id")),
        sa.Column("correction_reason", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("hours > 0 AND hours <= 24", name="ck_hours_range"),
    )

    # ── payroll_imports ───────────────────────────────────────────────────────
    op.create_table(
        "payroll_imports",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("import_date", sa.Date, nullable=False),
        sa.Column("payroll_period_start", sa.Date, nullable=False),
        sa.Column("payroll_period_end", sa.Date, nullable=False),
        sa.Column("source", sa.String(20), nullable=False, server_default="MANUAL"),
        sa.Column("status", sa.String(20), nullable=False, server_default="PENDING"),
        sa.Column("total_gross_payroll", sa.Numeric(15, 2), nullable=False, server_default="0"),
        sa.Column("total_employer_taxes", sa.Numeric(15, 2), nullable=False, server_default="0"),
        sa.Column("total_benefits", sa.Numeric(15, 2), nullable=False, server_default="0"),
        sa.Column("raw_data", postgresql.JSONB),
        sa.Column("imported_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── payroll_line_items ────────────────────────────────────────────────────
    op.create_table(
        "payroll_line_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("payroll_import_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("payroll_imports.id"), nullable=False),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("employee_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("employees.id"), nullable=False),
        sa.Column("gross_wages", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("employer_fica", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("employer_futa", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("employer_suta", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("health_insurance_employer", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("dental_vision_employer", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("retirement_employer_match", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("workers_comp", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("other_benefits", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("total_labor_cost", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── labor_distribution_runs ───────────────────────────────────────────────
    op.create_table(
        "labor_distribution_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("payroll_import_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("payroll_imports.id"), nullable=False),
        sa.Column("accounting_period_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("accounting_periods.id"), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="PENDING"),
        sa.Column("total_direct_labor", sa.Numeric(15, 2), nullable=False, server_default="0"),
        sa.Column("total_indirect_labor", sa.Numeric(15, 2), nullable=False, server_default="0"),
        sa.Column("total_fringe_applied", sa.Numeric(15, 2), nullable=False, server_default="0"),
        sa.Column("reconciliation_variance", sa.Numeric(15, 2), nullable=False, server_default="0"),
        sa.Column("journal_entry_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("journal_entries.id")),
        sa.Column("run_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("run_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── indirect_rate_pools ───────────────────────────────────────────────────
    op.create_table(
        "indirect_rate_pools",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("pool_name", sa.String(100), nullable=False),
        sa.Column("pool_type", sa.String(20), nullable=False),
        sa.Column("fiscal_year", sa.Integer, nullable=False),
        sa.Column("allocation_base", sa.String(40), nullable=False),
        sa.Column("description", sa.Text),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── indirect_rate_calculations ────────────────────────────────────────────
    op.create_table(
        "indirect_rate_calculations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("indirect_rate_pool_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("indirect_rate_pools.id"), nullable=False),
        sa.Column("accounting_period_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("accounting_periods.id"), nullable=False),
        sa.Column("rate_type", sa.String(20), nullable=False),
        sa.Column("total_pool_costs", sa.Numeric(15, 2), nullable=False),
        sa.Column("total_allocation_base", sa.Numeric(15, 2), nullable=False),
        sa.Column("calculated_rate", sa.Numeric(8, 6), nullable=False),
        sa.Column("variance_from_provisional", sa.Numeric(8, 6)),
        sa.Column("calculated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("calculated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("approved_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id")),
        sa.Column("notes", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── far31_unallowable_codes ───────────────────────────────────────────────
    op.create_table(
        "far31_unallowable_codes",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("far_citation", sa.String(50), nullable=False),
        sa.Column("category_name", sa.String(200), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("is_always_unallowable", sa.Boolean, nullable=False, server_default="true"),
        sa.Column("conditions", sa.Text),
        sa.Column("account_number_suggestion", sa.String(20)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── audit_log (append-only — enforced by trigger below) ───────────────────
    op.create_table(
        "audit_log",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("table_name", sa.String(100), nullable=False),
        sa.Column("record_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("action", sa.String(20), nullable=False),
        sa.Column("changed_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("changed_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("ip_address", postgresql.INET),
        sa.Column("user_agent", sa.Text),
        sa.Column("old_values", postgresql.JSONB),
        sa.Column("new_values", postgresql.JSONB),
        sa.Column("change_summary", sa.Text),
        sa.Column("session_id", sa.String(100)),
    )

    # ── sf1408_readiness_snapshots ────────────────────────────────────────────
    op.create_table(
        "sf1408_readiness_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("snapshot_date", sa.Date, nullable=False),
        sa.Column("overall_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("criterion_1_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("criterion_2_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("criterion_3_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("criterion_4_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("criterion_5_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("criterion_6_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("criterion_7_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("criterion_8_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("criterion_9_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("criterion_10_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("findings", postgresql.JSONB),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # ── CRITICAL: Append-only trigger on audit_log (DFARS 252.242-7006) ──────
    op.execute("""
        CREATE OR REPLACE FUNCTION prevent_audit_log_modification()
        RETURNS TRIGGER AS $$
        BEGIN
            RAISE EXCEPTION 'The audit_log table is append-only. UPDATE and DELETE operations are prohibited (DFARS 252.242-7006 compliance).';
            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.execute("""
        CREATE TRIGGER enforce_audit_log_immutability
        BEFORE UPDATE OR DELETE ON audit_log
        FOR EACH ROW EXECUTE FUNCTION prevent_audit_log_modification();
    """)

    # ── Index creation for performance ────────────────────────────────────────
    op.create_index("ix_audit_log_org_table", "audit_log", ["organization_id", "table_name"])
    op.create_index("ix_audit_log_record_id", "audit_log", ["record_id"])
    op.create_index("ix_audit_log_changed_at", "audit_log", ["changed_at"])
    op.create_index("ix_timesheets_employee_week", "timesheets", ["employee_id", "week_start_date"])
    op.create_index("ix_timesheet_entries_employee_date", "timesheet_entries", ["employee_id", "work_date"])
    op.create_index("ix_je_lines_contract", "journal_entry_lines", ["contract_id"])
    op.create_index("ix_je_lines_account", "journal_entry_lines", ["account_id"])
    op.create_index("ix_contracts_org_status", "contracts", ["organization_id", "status"])


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS enforce_audit_log_immutability ON audit_log")
    op.execute("DROP FUNCTION IF EXISTS prevent_audit_log_modification()")

    for table in [
        "sf1408_readiness_snapshots", "audit_log", "far31_unallowable_codes",
        "indirect_rate_calculations", "indirect_rate_pools",
        "labor_distribution_runs", "payroll_line_items", "payroll_imports",
        "timesheet_entries", "timesheets",
        "journal_entry_lines", "journal_entries",
        "accounting_periods", "contract_clins", "contracts",
        "chart_of_accounts", "employees", "users", "organizations",
    ]:
        op.drop_table(table)
