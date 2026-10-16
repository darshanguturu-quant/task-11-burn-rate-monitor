"""Deterministic Budget vs. Actuals Variance Analyzer."""

from decimal import Decimal
from typing import Dict, List, Optional
from src.models.finance import BudgetEntry, Transaction, VarianceAnalysis, VarianceItem


class VarianceAnalyzer:
    """Computes departmental and categorical budget overruns and savings."""

    def analyze(
        self,
        transactions: List[Transaction],
        budget_entries: List[BudgetEntry],
        target_period: str,
    ) -> VarianceAnalysis:
        """Calculate variances for a specific accounting period."""
        # Filter for the target period
        period_txs = [t for t in transactions if t.date == target_period]
        period_bgts = [b for b in budget_entries if b.period == target_period]

        # 1. Department aggregations
        dept_actuals: Dict[str, Decimal] = {}
        for t in period_txs:
            dept = t.department or "General"
            dept_actuals[dept] = dept_actuals.get(dept, Decimal("0.00")) + t.amount

        dept_budgets: Dict[str, Decimal] = {}
        for b in period_bgts:
            dept = b.department or "General"
            dept_budgets[dept] = dept_budgets.get(dept, Decimal("0.00")) + b.budget_amount

        all_depts = sorted(list(set(list(dept_actuals.keys()) + list(dept_budgets.keys()))))
        dept_items: List[VarianceItem] = []
        unfavorable_count = 0

        for d in all_depts:
            actual = dept_actuals.get(d, Decimal("0.00"))
            budget = dept_budgets.get(d, Decimal("0.00"))
            var_amt = actual - budget

            if budget > Decimal("0.00"):
                var_pct = float((var_amt / budget) * 100)
            elif actual > Decimal("0.00"):
                var_pct = 100.0
            else:
                var_pct = 0.0

            if budget == Decimal("0.00") and actual > Decimal("0.00"):
                status = "UNBUDGETED"
                unfavorable_count += 1
            elif var_amt > Decimal("0.00"):
                status = "UNFAVORABLE"
                unfavorable_count += 1
            elif var_amt < Decimal("0.00"):
                status = "FAVORABLE"
            else:
                status = "ON_TRACK"

            dept_items.append(
                VarianceItem(
                    entity_type="department",
                    name=d,
                    budgeted=budget,
                    actual=actual,
                    variance_amount=var_amt,
                    variance_pct=round(var_pct, 2),
                    status=status,
                )
            )

        # 2. Category aggregations
        cat_actuals: Dict[str, Decimal] = {}
        for t in period_txs:
            cat = t.category or "Operating"
            cat_actuals[cat] = cat_actuals.get(cat, Decimal("0.00")) + t.amount

        cat_budgets: Dict[str, Decimal] = {}
        for b in period_bgts:
            cat = b.category or "Operating"
            cat_budgets[cat] = cat_budgets.get(cat, Decimal("0.00")) + b.budget_amount

        all_cats = sorted(list(set(list(cat_actuals.keys()) + list(cat_budgets.keys()))))
        cat_items: List[VarianceItem] = []

        for c in all_cats:
            actual = cat_actuals.get(c, Decimal("0.00"))
            budget = cat_budgets.get(c, Decimal("0.00"))
            var_amt = actual - budget

            if budget > Decimal("0.00"):
                var_pct = float((var_amt / budget) * 100)
            elif actual > Decimal("0.00"):
                var_pct = 100.0
            else:
                var_pct = 0.0

            if budget == Decimal("0.00") and actual > Decimal("0.00"):
                status = "UNBUDGETED"
            elif var_amt > Decimal("0.00"):
                status = "UNFAVORABLE"
            elif var_amt < Decimal("0.00"):
                status = "FAVORABLE"
            else:
                status = "ON_TRACK"

            cat_items.append(
                VarianceItem(
                    entity_type="category",
                    name=c,
                    budgeted=budget,
                    actual=actual,
                    variance_amount=var_amt,
                    variance_pct=round(var_pct, 2),
                    status=status,
                )
            )

        # 3. Overall Period Totals
        total_bgt = sum((b.budgeted for b in dept_items), Decimal("0.00"))
        total_act = sum((b.actual for b in dept_items), Decimal("0.00"))
        tot_var_amt = total_act - total_bgt

        if total_bgt > Decimal("0.00"):
            tot_var_pct = float((tot_var_amt / total_bgt) * 100)
        elif total_act > Decimal("0.00"):
            tot_var_pct = 100.0
        else:
            tot_var_pct = 0.0

        return VarianceAnalysis(
            period=target_period,
            department_variances=dept_items,
            category_variances=cat_items,
            total_budget=total_bgt,
            total_actual=total_act,
            total_variance_amount=tot_var_amt,
            total_variance_pct=round(tot_var_pct, 2),
            unfavorable_count=unfavorable_count,
        )
