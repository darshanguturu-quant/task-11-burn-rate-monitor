"""Tests for configurable rule-based alert evaluation."""

from decimal import Decimal
from src.alerts.rule_evaluator import RuleAlertEvaluator
from src.config import Settings
from src.engine.consolidator import FinancialSummary
from src.models.alerts import AlertCategory, AlertSeverity
from src.models.finance import (
    BurnRateMetrics,
    HeadcountMetrics,
    RunwayMetrics,
    VarianceAnalysis,
    VarianceItem,
)


def test_critical_runway_alert():
    evaluator = RuleAlertEvaluator(settings=Settings())

    summary = FinancialSummary(
        period="2024-03",
        burn_metrics=BurnRateMetrics(
            period="2024-03",
            current_gross_burn=Decimal("200000.00"),
            current_net_burn=Decimal("200000.00"),
            rolling_gross_burn=Decimal("200000.00"),
            rolling_net_burn=Decimal("200000.00"),
        ),
        runway_metrics=RunwayMetrics(
            current_cash_balance=Decimal("800000.00"),
            runway_months_point_in_time=4.0,  # <= 6.0 critical threshold
            runway_months_rolling_avg=4.0,
            runway_months_defensive=4.0,
            is_cash_flow_positive=False,
            formatted_runway="4.0 months",
        ),
        headcount_metrics=HeadcountMetrics(
            total_active_employees=5,
            total_open_requisitions=0,
            annual_base_payroll=Decimal("600000.00"),
            monthly_base_payroll=Decimal("50000.00"),
            loaded_monthly_payroll=Decimal("60000.00"),
            loaded_annual_payroll=Decimal("720000.00"),
            headcount_gross_burn_ratio=0.30,
            department_headcounts={},
            department_loaded_monthly={},
            open_roles_monthly_run_rate_impact=Decimal("0.00"),
        ),
        variance_analysis=VarianceAnalysis(
            period="2024-03",
            department_variances=[],
            category_variances=[],
            total_budget=Decimal("200000.00"),
            total_actual=Decimal("200000.00"),
            total_variance_amount=Decimal("0.00"),
            total_variance_pct=0.0,
            unfavorable_count=0,
        ),
        assumptions={"currency_symbol": "$"},
    )

    alerts = evaluator.evaluate(summary)
    assert any(a.category == AlertCategory.RUNWAY and a.severity == AlertSeverity.CRITICAL for a in alerts)


def test_department_budget_overrun_alert():
    evaluator = RuleAlertEvaluator(settings=Settings())

    summary = FinancialSummary(
        period="2024-03",
        burn_metrics=BurnRateMetrics(
            period="2024-03",
            current_gross_burn=Decimal("100000.00"),
            current_net_burn=Decimal("100000.00"),
            rolling_gross_burn=Decimal("100000.00"),
            rolling_net_burn=Decimal("100000.00"),
        ),
        runway_metrics=RunwayMetrics(
            current_cash_balance=Decimal("5000000.00"),
            runway_months_point_in_time=50.0,
            runway_months_rolling_avg=50.0,
            runway_months_defensive=50.0,
            is_cash_flow_positive=False,
            formatted_runway="50.0 months",
        ),
        headcount_metrics=HeadcountMetrics(
            total_active_employees=2,
            total_open_requisitions=0,
            annual_base_payroll=Decimal("200000.00"),
            monthly_base_payroll=Decimal("16666.67"),
            loaded_monthly_payroll=Decimal("20000.00"),
            loaded_annual_payroll=Decimal("240000.00"),
            headcount_gross_burn_ratio=0.20,
            department_headcounts={},
            department_loaded_monthly={},
            open_roles_monthly_run_rate_impact=Decimal("0.00"),
        ),
        variance_analysis=VarianceAnalysis(
            period="2024-03",
            department_variances=[
                VarianceItem(
                    entity_type="department",
                    name="Engineering",
                    budgeted=Decimal("100000.00"),
                    actual=Decimal("130000.00"),
                    variance_amount=Decimal("30000.00"),  # > $25k and > 20% -> CRITICAL
                    variance_pct=30.0,
                    status="UNFAVORABLE",
                )
            ],
            category_variances=[],
            total_budget=Decimal("100000.00"),
            total_actual=Decimal("130000.00"),
            total_variance_amount=Decimal("30000.00"),
            total_variance_pct=30.0,
            unfavorable_count=1,
        ),
        assumptions={"currency_symbol": "$"},
    )

    alerts = evaluator.evaluate(summary)
    crit_dept = [a for a in alerts if a.category == AlertCategory.BUDGET_VARIANCE and a.severity == AlertSeverity.CRITICAL]
    assert len(crit_dept) == 1
    assert "Engineering" in crit_dept[0].title
