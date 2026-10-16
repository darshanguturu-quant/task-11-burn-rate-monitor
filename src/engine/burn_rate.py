"""Deterministic Burn Rate Calculator."""

from decimal import Decimal
from typing import Dict, List, Optional
from src.models.finance import (
    BurnRateMetrics,
    CashSnapshot,
    Transaction,
)


class BurnRateCalculator:
    """Calculates monthly Gross Burn, Net Burn, Rolling Averages, and MoM Acceleration."""

    def __init__(self, rolling_window_months: int = 3):
        self.rolling_window = rolling_window_months

    def calculate(
        self,
        transactions: List[Transaction],
        cash_snapshots: List[CashSnapshot],
        target_period: Optional[str] = None,
    ) -> BurnRateMetrics:
        """
        Compute burn rate metrics for the target period (defaults to latest available period).
        """
        # Group transaction outflows by period
        period_outflows: Dict[str, Decimal] = {}
        for tx in transactions:
            if tx.date and tx.date != "Unknown":
                period_outflows[tx.date] = period_outflows.get(tx.date, Decimal("0.00")) + tx.amount

        # Map cash snapshots for inflows and outflows
        period_inflows: Dict[str, Decimal] = {}
        period_cash_outflows: Dict[str, Decimal] = {}
        for snap in cash_snapshots:
            if snap.period and snap.period != "Unknown":
                if snap.inflows > Decimal("0.00"):
                    period_inflows[snap.period] = snap.inflows
                if snap.outflows > Decimal("0.00"):
                    period_cash_outflows[snap.period] = snap.outflows

        # Reconcile all recognized periods
        all_periods = sorted(list(set(list(period_outflows.keys()) + list(period_cash_outflows.keys()) + list(period_inflows.keys()))))
        if not all_periods:
            return BurnRateMetrics(
                period="N/A",
                current_gross_burn=Decimal("0.00"),
                current_net_burn=Decimal("0.00"),
                rolling_gross_burn=Decimal("0.00"),
                rolling_net_burn=Decimal("0.00"),
            )

        selected_period = target_period if (target_period and target_period in all_periods) else all_periods[-1]

        # Calculate monthly gross burn and net burn for each period
        gross_burn_series: Dict[str, Decimal] = {}
        net_burn_series: Dict[str, Decimal] = {}

        for p in all_periods:
            # Prefer transaction sum if present, otherwise fallback to cash snapshot outflow
            gross = period_outflows.get(p, period_cash_outflows.get(p, Decimal("0.00")))
            inflows = period_inflows.get(p, Decimal("0.00"))
            net = gross - inflows
            gross_burn_series[p] = gross
            net_burn_series[p] = net

        curr_gross = gross_burn_series.get(selected_period, Decimal("0.00"))
        curr_net = net_burn_series.get(selected_period, Decimal("0.00"))
        curr_inflows = period_inflows.get(selected_period, Decimal("0.00"))

        # Rolling window calculations
        curr_idx = all_periods.index(selected_period)
        window_start = max(0, curr_idx - self.rolling_window + 1)
        window_periods = all_periods[window_start : curr_idx + 1]

        rolling_gross = sum((gross_burn_series[p] for p in window_periods), Decimal("0.00")) / Decimal(len(window_periods))
        rolling_net = sum((net_burn_series[p] for p in window_periods), Decimal("0.00")) / Decimal(len(window_periods))

        # Month-over-Month changes
        mom_gross_change: Optional[float] = None
        mom_net_change: Optional[float] = None

        if curr_idx > 0:
            prev_period = all_periods[curr_idx - 1]
            prev_gross = gross_burn_series[prev_period]
            prev_net = net_burn_series[prev_period]

            if prev_gross > Decimal("0.00"):
                mom_gross_change = float(((curr_gross - prev_gross) / prev_gross) * 100)

            if prev_net != Decimal("0.00"):
                mom_net_change = float(((curr_net - prev_net) / abs(prev_net)) * 100)

        return BurnRateMetrics(
            period=selected_period,
            current_gross_burn=curr_gross,
            current_net_burn=curr_net,
            rolling_gross_burn=rolling_gross.quantize(Decimal("0.01")),
            rolling_net_burn=rolling_net.quantize(Decimal("0.01")),
            mom_gross_burn_change_pct=round(mom_gross_change, 2) if mom_gross_change is not None else None,
            mom_net_burn_change_pct=round(mom_net_change, 2) if mom_net_change is not None else None,
            inflows=curr_inflows,
        )
