"""Tests for loaded headcount costs, department breakdowns, and hiring impacts."""

from decimal import Decimal
from src.engine.headcount import HeadcountEngine
from src.models.finance import EmployeeRosterItem


def test_headcount_calculations():
    # 20% benefits multiplier
    engine = HeadcountEngine(benefits_multiplier=0.20)

    roster = [
        EmployeeRosterItem(employee_id="E1", name="Dev", department="Engineering", role="Dev", salary=Decimal("120000.00"), status="Active"),
        EmployeeRosterItem(employee_id="E2", name="Lead", department="Engineering", role="Lead", salary=Decimal("240000.00"), status="Active"),
        EmployeeRosterItem(employee_id="E3", name="Sales", department="Sales", role="AE", salary=Decimal("120000.00"), status="Active"),
        EmployeeRosterItem(employee_id="R1", name="Open", department="Engineering", role="Dev", salary=Decimal("120000.00"), status="Open"),
    ]

    metrics = engine.calculate(roster, current_gross_burn=Decimal("100000.00"))

    assert metrics.total_active_employees == 3
    assert metrics.total_open_requisitions == 1

    # Base annual: 120k + 240k + 120k = 480k
    assert metrics.annual_base_payroll == Decimal("480000.00")
    # Base monthly: 480k / 12 = 40,000.00
    assert metrics.monthly_base_payroll == Decimal("40000.00")

    # Loaded annual: 480k * 1.20 = 576,000.00
    assert metrics.loaded_annual_payroll == Decimal("576000.00")
    # Loaded monthly: 576k / 12 = 48,000.00
    assert metrics.loaded_monthly_payroll == Decimal("48000.00")

    # Ratio of 100k gross burn: 48k / 100k = 0.48
    assert metrics.headcount_gross_burn_ratio == 0.48

    # Department counts: Engineering=2, Sales=1
    assert metrics.department_headcounts == {"Engineering": 2, "Sales": 1}

    # Open role monthly impact: 120k * 1.20 / 12 = 12,000.00
    assert metrics.open_roles_monthly_run_rate_impact == Decimal("12000.00")
