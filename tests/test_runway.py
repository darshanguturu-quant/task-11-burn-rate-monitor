"""Tests for cash runway forecasting, scenarios, and zero/negative burn safety."""

from decimal import Decimal
from src.engine.runway import RunwayEstimator
from src.models.finance import BurnRateMetrics, CashSnapshot


def test_standard_runway():
    burn = BurnRateMetrics(
        period="2024-03",
        current_gross_burn=Decimal("150000.00"),
        current_net_burn=Decimal("100000.00"),
        rolling_gross_burn=Decimal("140000.00"),
        rolling_net_burn=Decimal("90000.00"),
    )
    cash = [
        CashSnapshot(period="2024-03", cash_balance=Decimal("1000000.00"), inflows=Decimal("50000.00"), outflows=Decimal("150000.00"))
    ]

    res = RunwayEstimator.calculate(cash, burn)

    # Point-in-time: 1,000,000 / 100,000 = 10.0 months
    assert res.runway_months_point_in_time == 10.0
    # Rolling avg: 1,000,000 / 90,000 = 11.11 months
    assert res.runway_months_rolling_avg == 11.11
    # Defensive: 1,000,000 / 150,000 = 6.67 months
    assert res.runway_months_defensive == 6.67
    assert not res.is_cash_flow_positive


def test_zero_or_negative_burn_profitable():
    burn = BurnRateMetrics(
        period="2024-03",
        current_gross_burn=Decimal("100000.00"),
        current_net_burn=Decimal("-20000.00"),  # Cash flow positive!
        rolling_gross_burn=Decimal("100000.00"),
        rolling_net_burn=Decimal("-10000.00"),
    )
    cash = [
        CashSnapshot(period="2024-03", cash_balance=Decimal("500000.00"), inflows=Decimal("120000.00"), outflows=Decimal("100000.00"))
    ]

    res = RunwayEstimator.calculate(cash, burn)

    assert res.is_cash_flow_positive
    assert res.formatted_runway == "Profitable / Self-Sustaining"
