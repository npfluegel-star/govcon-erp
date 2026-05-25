import uuid
from datetime import datetime, timezone
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.payroll import PayrollImport, PayrollLineItem, PayrollStatus
from app.models.labor_distribution import LaborDistributionRun, DistributionStatus
from app.models.accounting_period import AccountingPeriod, PeriodStatus
from app.models.timesheet import TimesheetEntry, CostObjective
from app.models.employee import Employee
from app.schemas.payroll import PayrollImportCreate, PayrollImportOut
from app.core.auth import get_current_active_user, require_admin_or_controller
from typing import List

router = APIRouter(prefix="/payroll", tags=["payroll"])


@router.post("/import", response_model=PayrollImportOut, status_code=201)
async def import_payroll(
    payload: PayrollImportCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    payroll = PayrollImport(
        organization_id=current_user.organization_id,
        import_date=payload.import_date,
        payroll_period_start=payload.payroll_period_start,
        payroll_period_end=payload.payroll_period_end,
        source=payload.source,
        status=PayrollStatus.PENDING,
        raw_data=payload.raw_data,
        imported_by=current_user.id,
    )
    db.add(payroll)
    await db.flush()

    total_gross = Decimal("0")
    total_taxes = Decimal("0")
    total_benefits = Decimal("0")

    for item in payload.line_items:
        employer_taxes = item.employer_fica + item.employer_futa + item.employer_suta
        employer_benefits = (
            item.health_insurance_employer + item.dental_vision_employer +
            item.retirement_employer_match + item.workers_comp + item.other_benefits
        )
        total_cost = item.gross_wages + employer_taxes + employer_benefits

        line = PayrollLineItem(
            payroll_import_id=payroll.id,
            organization_id=current_user.organization_id,
            employee_id=item.employee_id,
            gross_wages=item.gross_wages,
            employer_fica=item.employer_fica,
            employer_futa=item.employer_futa,
            employer_suta=item.employer_suta,
            health_insurance_employer=item.health_insurance_employer,
            dental_vision_employer=item.dental_vision_employer,
            retirement_employer_match=item.retirement_employer_match,
            workers_comp=item.workers_comp,
            other_benefits=item.other_benefits,
            total_labor_cost=total_cost,
        )
        db.add(line)

        total_gross += item.gross_wages
        total_taxes += employer_taxes
        total_benefits += employer_benefits

    payroll.total_gross_payroll = total_gross
    payroll.total_employer_taxes = total_taxes
    payroll.total_benefits = total_benefits
    payroll.status = PayrollStatus.COMPLETED

    await db.flush()
    return payroll


@router.get("/imports", response_model=List[PayrollImportOut])
async def list_imports(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(
        select(PayrollImport)
        .where(PayrollImport.organization_id == current_user.organization_id)
        .order_by(PayrollImport.import_date.desc())
    )
    return result.scalars().all()


@router.post("/imports/{import_id}/run-distribution")
async def run_labor_distribution(
    import_id: uuid.UUID,
    period_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_controller),
):
    """
    Distribute payroll costs across contracts and indirect pools based on timesheet data.
    Creates a journal entry with the distribution results.
    """
    payroll_result = await db.execute(
        select(PayrollImport).where(
            PayrollImport.id == import_id,
            PayrollImport.organization_id == current_user.organization_id,
        )
    )
    payroll = payroll_result.scalar_one_or_none()
    if not payroll:
        raise HTTPException(status_code=404, detail="Payroll import not found")

    period_result = await db.execute(
        select(AccountingPeriod).where(
            AccountingPeriod.id == period_id,
            AccountingPeriod.organization_id == current_user.organization_id,
        )
    )
    period = period_result.scalar_one_or_none()
    if not period:
        raise HTTPException(status_code=404, detail="Accounting period not found")
    if period.status != PeriodStatus.OPEN:
        raise HTTPException(status_code=409, detail="Accounting period is not open")

    run = LaborDistributionRun(
        organization_id=current_user.organization_id,
        payroll_import_id=import_id,
        accounting_period_id=period_id,
        status=DistributionStatus.PENDING,
        total_direct_labor=Decimal("0"),
        total_indirect_labor=Decimal("0"),
        total_fringe_applied=Decimal("0"),
        reconciliation_variance=Decimal("0"),
        run_by=current_user.id,
        run_at=datetime.now(timezone.utc),
    )
    db.add(run)
    await db.flush()

    # Calculate distribution by examining timesheets in the payroll period
    total_direct = Decimal("0")
    total_indirect = Decimal("0")

    line_items_result = await db.execute(
        select(PayrollLineItem).where(PayrollLineItem.payroll_import_id == import_id)
    )
    line_items = line_items_result.scalars().all()

    for li in line_items:
        # Get timesheet hours for this employee in the payroll period
        ts_result = await db.execute(
            select(TimesheetEntry).where(
                TimesheetEntry.employee_id == li.employee_id,
                TimesheetEntry.work_date >= payroll.payroll_period_start,
                TimesheetEntry.work_date <= payroll.payroll_period_end,
                TimesheetEntry.is_correcting_entry == False,
            )
        )
        ts_entries = ts_result.scalars().all()

        direct_hours = sum(e.hours for e in ts_entries if e.cost_objective == CostObjective.DIRECT)
        indirect_hours = sum(e.hours for e in ts_entries if e.cost_objective != CostObjective.DIRECT)
        total_hours = direct_hours + indirect_hours

        if total_hours > 0:
            direct_wages = li.gross_wages * (direct_hours / total_hours)
            indirect_wages = li.gross_wages - direct_wages
            total_direct += direct_wages
            total_indirect += indirect_wages

    total_fringe = total_direct + total_indirect  # Simplified: fringe applies to all wages
    variance = payroll.total_gross_payroll - (total_direct + total_indirect)

    run.total_direct_labor = total_direct
    run.total_indirect_labor = total_indirect
    run.total_fringe_applied = total_fringe
    run.reconciliation_variance = variance
    run.status = DistributionStatus.COMPLETED if abs(variance) < Decimal("0.01") else DistributionStatus.FAILED

    await db.flush()

    return {
        "run_id": str(run.id),
        "status": run.status,
        "total_direct_labor": float(total_direct),
        "total_indirect_labor": float(total_indirect),
        "total_fringe_applied": float(total_fringe),
        "reconciliation_variance": float(variance),
        "variance_clean": abs(variance) < Decimal("0.01"),
    }
