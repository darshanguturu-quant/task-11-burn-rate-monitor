"""Deterministic Cash Runway Estimator."""

from decimal import Decimal
from typing import List, Optional
from src.models.finance import BurnRateMetrics, CashSnapshot, RunwayMetrics


class RunwayEstimator:
    """Computes liquid cash runway across multiple scenarios with division-by-zero protection."""

    @staticmethod
    def calculate(
        cash_snapshots: List[CashSnapshot],
        burn_metrics: BurnRateMetrics,
        override_cash_balance: Optional[Decimal] = None,
    ) -> RunwayMetrics:
        """Calculate runway metrics based on latest cash balance and burn metrics."""
        # Determine latest cash balance
        if override_cash_balance is not None:
            cash = override_cash_balance
        elif cash_snapshots:
            # Find matching period or use last snapshot
            matching = [s for s in cash_snapshots if s.period == burn_metrics.period]
            cash = matching[0].cash_balance if matching else cash_snapshots[-1].cash_balance
        else:
            cash = Decimal("0.00")

        curr_net = burn_metrics.current_net_burn
        rolling_net = burn_metrics.rolling_net_burn
        curr_gross = burn_metrics.current_gross_burn

        is_cf_positive = curr_net <= Decimal("0.00")

        # 1. Point-in-time runway
        if curr_net <= Decimal("0.00"):
            runway_pit = float("inf")
        else:
            runway_pit = float(cash / curr_net)

        # 2. Rolling average runway
        if rolling_net <= Decimal("0.00"):
            runway_rolling = float("inf")
        else:
            runway_rolling = float(cash / rolling_net)

        # 3. Defensive runway (Zero-revenue assumption)
        if curr_gross <= Decimal("0.00"):
            runway_defensive = float("inf")
        else:
            runway_defensive = float(cash / curr_gross)

        # Format user-friendly string
        if is_cf_positive:
            formatted = "Profitable / Self-Sustaining"
        else:
            formatted = f"{runway_pit:.1f} months (PIT) / {runway_rolling:.1f} months ({burn_metrics.period} 3-mo avg)"

        return RunwayMetrics(
            current_cash_balance=cash,
            runway_months_point_in_time=round(runway_pit, 2) if runway_pit != float("inf") else 999.0,
            runway_months_rolling_avg=round(runway_rolling, 2) if runway_rolling != float("inf") else 999.0,
            runway_months_defensive=round(runway_defensive, 2) if runway_defensive != float("inf") else 999.0,
            is_cash_flow_positive=is_cf_positive,
            formatted_runway=formatted,
        )
