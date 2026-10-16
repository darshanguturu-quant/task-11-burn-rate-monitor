"""Tests for budget vs actuals variance analysis."""

from decimal import Decimal
from src.engine.variance import VarianceAnalyzer
from src.models.finance import BudgetEntry, Transaction


def test_variance_analysis():
    analyzer = VarianceAnalyzer()

    txs = [
        # Engineering actual spend: 120,000 (over budget by 20,000 -> +20%)
        Transaction(date="2024-03", department="Engineering", category="Cloud", amount=Decimal("50000.00")),
        Transaction(date="2024-03", department="Engineering", category="Comp", amount=Decimal("70000.00")),
        # Sales actual spend: 30,000 (under budget by 10,000 -> -25%)
        Transaction(date="2024-03", department="Sales", category="Marketing", amount=Decimal("30000.00")),
        # Legal actual spend: 5,000 (unbudgeted)
        Transaction(date="2024-03", department="Legal", category="Fees", amount=Decimal("5000.00")),
    ]

    budget = [
        BudgetEntry(period="2024-03", department="Engineering", category="All", budget_amount=Decimal("100000.00")),
        BudgetEntry(period="2024-03", department="Sales", category="All", budget_amount=Decimal("40000.00")),
    ]

    analysis = analyzer.analyze(txs, budget, target_period="2024-03")

    depts = {d.name: d for d in analysis.department_variances}

    # Engineering check
    assert depts["Engineering"].actual == Decimal("120000.00")
    assert depts["Engineering"].budgeted == Decimal("100000.00")
    assert depts["Engineering"].variance_amount == Decimal("20000.00")
    assert depts["Engineering"].variance_pct == 20.0
    assert depts["Engineering"].status == "UNFAVORABLE"

    # Sales check
    assert depts["Sales"].actual == Decimal("30000.00")
    assert depts["Sales"].budgeted == Decimal("40000.00")
    assert depts["Sales"].variance_amount == Decimal("-10000.00")
    assert depts["Sales"].variance_pct == -25.0
    assert depts["Sales"].status == "FAVORABLE"

    # Legal check (unbudgeted)
    assert depts["Legal"].actual == Decimal("5000.00")
    assert depts["Legal"].budgeted == Decimal("0.00")
    assert depts["Legal"].status == "UNBUDGETED"
    assert depts["Legal"].variance_pct == 100.0

    # Overall totals: Total Budget = 140,000; Total Actual = 155,000; Total Var = +15,000 (+10.71%)
    assert analysis.total_budget == Decimal("140000.00")
    assert analysis.total_actual == Decimal("155000.00")
    assert analysis.total_variance_amount == Decimal("15000.00")
    assert analysis.total_variance_pct == 10.71
    assert analysis.unfavorable_count == 2
