"""Tests for 100% deterministic burn rate calculations and rolling averages."""

from decimal import Decimal
from src.engine.burn_rate import BurnRateCalculator
from src.models.finance import CashSnapshot, Transaction


def test_burn_rate_single_month():
    calc = BurnRateCalculator(rolling_window_months=3)
    txs = [
        Transaction(date="2024-01", department="Eng", category="Cloud", amount=Decimal("20000.00")),
        Transaction(date="2024-01", department="Eng", category="Salaries", amount=Decimal("80000.00")),
    ]
    cash = [
        CashSnapshot(period="2024-01", cash_balance=Decimal("1000000.00"), inflows=Decimal("15000.00"), outflows=Decimal("100000.00")),
    ]

    metrics = calc.calculate(txs, cash, target_period="2024-01")

    assert metrics.current_gross_burn == Decimal("100000.00")
    assert metrics.current_net_burn == Decimal("85000.00")
    assert metrics.inflows == Decimal("15000.00")
    assert metrics.rolling_gross_burn == Decimal("100000.00")
    assert metrics.rolling_net_burn == Decimal("85000.00")
    assert metrics.mom_net_burn_change_pct is None  # First month has no prior


def test_burn_rate_multi_month_rolling_and_mom():
    calc = BurnRateCalculator(rolling_window_months=3)
    txs = [
        # Jan: gross 100k, in 10k -> net 90k
        Transaction(date="2024-01", department="Eng", category="All", amount=Decimal("100000.00")),
        # Feb: gross 120k, in 20k -> net 100k
        Transaction(date="2024-02", department="Eng", category="All", amount=Decimal("120000.00")),
        # Mar: gross 150k, in 30k -> net 120k
        Transaction(date="2024-03", department="Eng", category="All", amount=Decimal("150000.00")),
    ]
    cash = [
        CashSnapshot(period="2024-01", cash_balance=Decimal("900000.00"), inflows=Decimal("10000.00"), outflows=Decimal("100000.00")),
        CashSnapshot(period="2024-02", cash_balance=Decimal("800000.00"), inflows=Decimal("20000.00"), outflows=Decimal("120000.00")),
        CashSnapshot(period="2024-03", cash_balance=Decimal("680000.00"), inflows=Decimal("30000.00"), outflows=Decimal("150000.00")),
    ]

    metrics = calc.calculate(txs, cash, target_period="2024-03")

    # Mar current
    assert metrics.current_gross_burn == Decimal("150000.00")
    assert metrics.current_net_burn == Decimal("120000.00")

    # 3-Month Rolling Gross: (100k + 120k + 150k) / 3 = 123,333.33
    assert metrics.rolling_gross_burn == Decimal("123333.33")

    # 3-Month Rolling Net: (90k + 100k + 120k) / 3 = 103,333.33
    assert metrics.rolling_net_burn == Decimal("103333.33")

    # MoM Net Change from Feb (100k) to Mar (120k): (120 - 100) / 100 = +20.0%
    assert metrics.mom_net_burn_change_pct == 20.0
