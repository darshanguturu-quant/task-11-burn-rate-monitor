"""Tests for thin LLM layer prompt templates and fallback narrative generator."""

from decimal import Decimal
from src.engine.consolidator import FinancialSummary
from src.llm.claude_runner import ClaudeRunner
from src.llm.narrative import NarrativeSynthesizer
from src.llm.prompt_templates import build_alert_brief_prompt, build_variance_narrative_prompt
from src.models.alerts import AlertCategory, AlertSeverity, TriggeredAlert
from src.models.finance import (
    BurnRateMetrics,
    HeadcountMetrics,
    RunwayMetrics,
    VarianceAnalysis,
    VarianceItem,
)


def _build_mock_summary():
    return FinancialSummary(
        period="2024-03",
        burn_metrics=BurnRateMetrics(
            period="2024-03",
            current_gross_burn=Decimal("200000.00"),
            current_net_burn=Decimal("180000.00"),
            rolling_gross_burn=Decimal("190000.00"),
            rolling_net_burn=Decimal("170000.00"),
            mom_net_burn_change_pct=15.0,
            inflows=Decimal("20000.00"),
        ),
        runway_metrics=RunwayMetrics(
            current_cash_balance=Decimal("1800000.00"),
            runway_months_point_in_time=10.0,
            runway_months_rolling_avg=10.59,
            runway_months_defensive=9.0,
            is_cash_flow_positive=False,
            formatted_runway="10.0 months (PIT) / 10.6 months (3-mo avg)",
        ),
        headcount_metrics=HeadcountMetrics(
            total_active_employees=8,
            total_open_requisitions=2,
            annual_base_payroll=Decimal("1000000.00"),
            monthly_base_payroll=Decimal("83333.33"),
            loaded_monthly_payroll=Decimal("100000.00"),
            loaded_annual_payroll=Decimal("1200000.00"),
            headcount_gross_burn_ratio=0.50,
            department_headcounts={"Engineering": 5, "Sales": 3},
            department_loaded_monthly={},
            open_roles_monthly_run_rate_impact=Decimal("20000.00"),
        ),
        variance_analysis=VarianceAnalysis(
            period="2024-03",
            department_variances=[
                VarianceItem(
                    entity_type="department",
                    name="Engineering",
                    budgeted=Decimal("100000.00"),
                    actual=Decimal("125000.00"),
                    variance_amount=Decimal("25000.00"),
                    variance_pct=25.0,
                    status="UNFAVORABLE",
                )
            ],
            category_variances=[],
            total_budget=Decimal("150000.00"),
            total_actual=Decimal("175000.00"),
            total_variance_amount=Decimal("25000.00"),
            total_variance_pct=16.67,
            unfavorable_count=1,
        ),
        assumptions={"currency_symbol": "$", "calculation_method": "Deterministic Python"},
    )


def test_prompt_template_builder():
    summary = _build_mock_summary()
    prompt = build_variance_narrative_prompt(summary)

    # Assert exact numbers are injected into prompt
    assert "$200,000.00" in prompt
    assert "$180,000.00" in prompt
    assert "Engineering" in prompt
    assert "+$25,000.00 (+25.0%)" in prompt
    assert "CRITICAL CONSTRAINT: You must NEVER calculate, invent, extrapolate, or alter any numbers." in prompt


def test_narrative_fallback_synthesizer():
    summary = _build_mock_summary()
    # Force mock runner where is_available is False
    runner = ClaudeRunner()
    synthesizer = NarrativeSynthesizer(runner=runner)

    narrative = synthesizer.generate_variance_narrative(summary)

    # Verify fallback narrative is informative and contains exact deterministic numbers
    assert "Gross Burn Rate of $200,000.00" in narrative
    assert "Net Burn Rate of $180,000.00" in narrative
    assert "Engineering (+$25,000.00 or +25.0%)" in narrative


def test_alert_brief_fallback():
    summary = _build_mock_summary()
    alerts = [
        TriggeredAlert(
            id="A1",
            category=AlertCategory.RUNWAY,
            severity=AlertSeverity.WARNING,
            title="Runway Warning",
            message="10 months runway remaining.",
            metric_name="runway",
            metric_value="10.0",
            threshold="<= 12",
            recommended_action="Review hiring.",
        )
    ]
    synthesizer = NarrativeSynthesizer()
    brief = synthesizer.generate_alert_brief(summary, alerts)

    assert "Executive Alert Brief" in brief
    assert "1 Warning" in brief
    assert "Recommended CFO Inquiries:" in brief
