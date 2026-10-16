"""Deterministic Headcount & Payroll Cost Engine."""

from decimal import Decimal
from typing import Dict, List
from src.models.finance import EmployeeRosterItem, HeadcountMetrics


class HeadcountEngine:
    """Calculates loaded personnel expenditures, departmental allocation, and hiring impact."""

    def __init__(self, benefits_multiplier: float = 0.20):
        self.benefits_multiplier = Decimal(str(benefits_multiplier))

    def calculate(
        self,
        roster: List[EmployeeRosterItem],
        current_gross_burn: Decimal,
    ) -> HeadcountMetrics:
        """Compute fully loaded compensation costs and department rollups."""
        active_employees = [e for e in roster if e.status.lower() == "active"]
        open_roles = [e for e in roster if e.status.lower() in ["open", "planned", "recruiting", "pipeline"]]

        # 1. Base Payroll sums
        annual_base = sum((e.salary for e in active_employees), Decimal("0.00"))
        monthly_base = (annual_base / Decimal("12")).quantize(Decimal("0.01"))

        # 2. Fully loaded compensation (Base + Benefits/Taxes)
        load_factor = Decimal("1.0") + self.benefits_multiplier
        loaded_annual = (annual_base * load_factor).quantize(Decimal("0.01"))
        loaded_monthly = (monthly_base * load_factor).quantize(Decimal("0.01"))

        # 3. Ratio of gross burn consumed by headcount
        if current_gross_burn > Decimal("0.00"):
            ratio = float(loaded_monthly / current_gross_burn)
        else:
            ratio = 0.0

        # 4. Department rollups
        dept_counts: Dict[str, int] = {}
        dept_loaded_monthly: Dict[str, Decimal] = {}

        for emp in active_employees:
            dept = emp.department or "General"
            dept_counts[dept] = dept_counts.get(dept, 0) + 1
            emp_monthly_loaded = (emp.salary / Decimal("12")) * load_factor
            dept_loaded_monthly[dept] = (dept_loaded_monthly.get(dept, Decimal("0.00")) + emp_monthly_loaded).quantize(Decimal("0.01"))

        # 5. Open requisition forward run-rate impact
        open_annual = sum((e.salary for e in open_roles), Decimal("0.00"))
        open_monthly_loaded = ((open_annual / Decimal("12")) * load_factor).quantize(Decimal("0.01"))

        return HeadcountMetrics(
            total_active_employees=len(active_employees),
            total_open_requisitions=len(open_roles),
            annual_base_payroll=annual_base,
            monthly_base_payroll=monthly_base,
            loaded_monthly_payroll=loaded_monthly,
            loaded_annual_payroll=loaded_annual,
            headcount_gross_burn_ratio=round(ratio, 4),
            department_headcounts=dept_counts,
            department_loaded_monthly=dept_loaded_monthly,
            open_roles_monthly_run_rate_impact=open_monthly_loaded,
        )
