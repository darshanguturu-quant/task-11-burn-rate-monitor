"""Financial Engine Consolidator orchestrating deterministic calculations."""

from decimal import Decimal
from typing import Any, Dict, Optional
from src.config import Settings
from src.engine.burn_rate import BurnRateCalculator
from src.engine.headcount import HeadcountEngine
from src.engine.runway import RunwayEstimator
from src.engine.variance import VarianceAnalyzer
from src.models.finance import (
    BurnRateMetrics,
    ConsolidatedFinancials,
    HeadcountMetrics,
    RunwayMetrics,
    VarianceAnalysis,
)


class FinancialSummary:
    """Consolidated container for all deterministic financial calculations."""

    def __init__(
        self,
        period: str,
        burn_metrics: BurnRateMetrics,
        runway_metrics: RunwayMetrics,
        headcount_metrics: HeadcountMetrics,
        variance_analysis: VarianceAnalysis,
        assumptions: Dict[str, Any],
    ):
        self.period = period
        self.burn_metrics = burn_metrics
        self.runway_metrics = runway_metrics
        self.headcount_metrics = headcount_metrics
        self.variance_analysis = variance_analysis
        self.assumptions = assumptions

    def to_dict(self) -> Dict[str, Any]:
        """Convert entire financial summary to JSON-serializable dictionary."""
        return {
            "period": self.period,
            "burn_metrics": {
                "current_gross_burn": float(self.burn_metrics.current_gross_burn),
                "current_net_burn": float(self.burn_metrics.current_net_burn),
                "rolling_gross_burn": float(self.burn_metrics.rolling_gross_burn),
                "rolling_net_burn": float(self.burn_metrics.rolling_net_burn),
                "mom_gross_burn_change_pct": self.burn_metrics.mom_gross_burn_change_pct,
                "mom_net_burn_change_pct": self.burn_metrics.mom_net_burn_change_pct,
                "inflows": float(self.burn_metrics.inflows),
            },
            "runway_metrics": {
                "current_cash_balance": float(self.runway_metrics.current_cash_balance),
                "runway_months_point_in_time": self.runway_metrics.runway_months_point_in_time,
                "runway_months_rolling_avg": self.runway_metrics.runway_months_rolling_avg,
                "runway_months_defensive": self.runway_metrics.runway_months_defensive,
                "is_cash_flow_positive": self.runway_metrics.is_cash_flow_positive,
                "formatted_runway": self.runway_metrics.formatted_runway,
            },
            "headcount_metrics": {
                "total_active_employees": self.headcount_metrics.total_active_employees,
                "total_open_requisitions": self.headcount_metrics.total_open_requisitions,
                "annual_base_payroll": float(self.headcount_metrics.annual_base_payroll),
                "monthly_base_payroll": float(self.headcount_metrics.monthly_base_payroll),
                "loaded_monthly_payroll": float(self.headcount_metrics.loaded_monthly_payroll),
                "loaded_annual_payroll": float(self.headcount_metrics.loaded_annual_payroll),
                "headcount_gross_burn_ratio": self.headcount_metrics.headcount_gross_burn_ratio,
                "department_headcounts": self.headcount_metrics.department_headcounts,
                "department_loaded_monthly": {k: float(v) for k, v in self.headcount_metrics.department_loaded_monthly.items()},
                "open_roles_monthly_run_rate_impact": float(self.headcount_metrics.open_roles_monthly_run_rate_impact),
            },
            "variance_analysis": {
                "period": self.variance_analysis.period,
                "total_budget": float(self.variance_analysis.total_budget),
                "total_actual": float(self.variance_analysis.total_actual),
                "total_variance_amount": float(self.variance_analysis.total_variance_amount),
                "total_variance_pct": self.variance_analysis.total_variance_pct,
                "unfavorable_count": self.variance_analysis.unfavorable_count,
                "departments": [
                    {
                        "name": d.name,
                        "budgeted": float(d.budgeted),
                        "actual": float(d.actual),
                        "variance_amount": float(d.variance_amount),
                        "variance_pct": d.variance_pct,
                        "status": d.status,
                    }
                    for d in self.variance_analysis.department_variances
                ],
                "categories": [
                    {
                        "name": c.name,
                        "budgeted": float(c.budgeted),
                        "actual": float(c.actual),
                        "variance_amount": float(c.variance_amount),
                        "variance_pct": c.variance_pct,
                        "status": c.status,
                    }
                    for c in self.variance_analysis.category_variances
                ],
            },
            "assumptions": self.assumptions,
        }


class FinanceEngine:
    """Orchestrates all deterministic financial calculations."""

    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or Settings()
        self.burn_calc = BurnRateCalculator(
            rolling_window_months=self.settings.assumptions.rolling_window_months
        )
        self.runway_calc = RunwayEstimator()
        self.headcount_calc = HeadcountEngine(
            benefits_multiplier=self.settings.assumptions.benefits_multiplier
        )
        self.variance_calc = VarianceAnalyzer()

    def run(
        self,
        financials: ConsolidatedFinancials,
        target_period: Optional[str] = None,
        override_cash_balance: Optional[Decimal] = None,
    ) -> FinancialSummary:
        """Execute 100% deterministic calculations across all financial dimensions."""
        # 1. Burn Rate
        burn_metrics = self.burn_calc.calculate(
            transactions=financials.transactions,
            cash_snapshots=financials.cash_snapshots,
            target_period=target_period,
        )
        period = burn_metrics.period

        # 2. Runway
        runway_metrics = self.runway_calc.calculate(
            cash_snapshots=financials.cash_snapshots,
            burn_metrics=burn_metrics,
            override_cash_balance=override_cash_balance,
        )

        # 3. Headcount
        headcount_metrics = self.headcount_calc.calculate(
            roster=financials.headcount_roster,
            current_gross_burn=burn_metrics.current_gross_burn,
        )

        # 4. Variance
        variance_analysis = self.variance_calc.analyze(
            transactions=financials.transactions,
            budget_entries=financials.budget_entries,
            target_period=period,
        )

        assumptions_dict = {
            "benefits_multiplier": self.settings.assumptions.benefits_multiplier,
            "rolling_window_months": self.settings.assumptions.rolling_window_months,
            "currency_symbol": self.settings.assumptions.currency_symbol,
            "calculation_method": "Deterministic Python Decimal Arithmetic (GAAP-aligned)",
        }

        return FinancialSummary(
            period=period,
            burn_metrics=burn_metrics,
            runway_metrics=runway_metrics,
            headcount_metrics=headcount_metrics,
            variance_analysis=variance_analysis,
            assumptions=assumptions_dict,
        )
