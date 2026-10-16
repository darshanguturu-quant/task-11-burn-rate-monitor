"""Data cleaning, sanitization, and Pydantic validation for ingested tables."""

from decimal import Decimal, InvalidOperation
import re
from typing import Any, List
import pandas as pd

from src.models.finance import (
    Transaction,
    BudgetEntry,
    CashSnapshot,
    EmployeeRosterItem,
)


def parse_decimal(val: Any, default: Decimal = Decimal("0.00")) -> Decimal:
    """Safely convert strings, floats, ints, currency notations to Decimal."""
    if val is None or pd.isna(val):
        return default
    if isinstance(val, (int, float)):
        # Convert float through string to avoid representation artifacts
        return Decimal(f"{val:.2f}")
    if isinstance(val, Decimal):
        return val

    s = str(val).strip()
    if not s or s.lower() in ["nan", "none", "null", "-", "n/a"]:
        return default

    # Check for accounting negative format: (1,234.50)
    is_negative = False
    if s.startswith("(") and s.endswith(")"):
        is_negative = True
        s = s[1:-1]

    # Remove currency symbols and formatting commas
    s = re.sub(r"[^\d.]", "", s)
    if not s:
        return default

    try:
        dec = Decimal(s)
        return -dec if is_negative else dec
    except InvalidOperation:
        return default


def parse_period(val: Any) -> str:
    """Normalize date or period string to YYYY-MM format."""
    if val is None or pd.isna(val):
        return "Unknown"
    if isinstance(val, (pd.Timestamp, pd.DatetimeIndex)):
        return val.strftime("%Y-%m")

    s = str(val).strip()
    if not s:
        return "Unknown"

    # Match YYYY-MM or YYYY-MM-DD
    match_ym = re.search(r"(\d{4})[-/.](\d{1,2})", s)
    if match_ym:
        year, month = match_ym.groups()
        return f"{int(year):04d}-{int(month):02d}"

    # Try pandas parsing
    try:
        dt = pd.to_datetime(s)
        return dt.strftime("%Y-%m")
    except Exception:
        return s[:7]


class DataValidator:
    """Validates and coerces cleaned DataFrames into domain models."""

    @staticmethod
    def validate_actuals(df: pd.DataFrame, col_map: dict) -> List[Transaction]:
        """Convert actuals dataframe to Transaction models."""
        # Invert col_map: canonical_key -> original_col
        rev_map = {v: k for k, v in col_map.items()}
        transactions: List[Transaction] = []

        date_col = rev_map.get("date")
        dept_col = rev_map.get("department")
        cat_col = rev_map.get("category")
        amt_col = rev_map.get("amount")
        desc_col = rev_map.get("description")

        for _, row in df.iterrows():
            amt = parse_decimal(row.get(amt_col) if amt_col else 0)
            if amt <= Decimal("0.00"):
                continue  # skip zero or negative actual expense line items
            period = parse_period(row.get(date_col) if date_col else None)
            dept = str(row.get(dept_col, "General")).strip() if dept_col else "General"
            cat = str(row.get(cat_col, "Operating")).strip() if cat_col else "Operating"
            desc = str(row.get(desc_col, "")).strip() if desc_col else ""

            transactions.append(
                Transaction(
                    date=period,
                    department=dept or "General",
                    category=cat or "Operating",
                    amount=amt,
                    description=desc,
                )
            )
        return transactions

    @staticmethod
    def validate_budget(df: pd.DataFrame, col_map: dict) -> List[BudgetEntry]:
        """Convert budget dataframe to BudgetEntry models."""
        rev_map = {v: k for k, v in col_map.items()}
        entries: List[BudgetEntry] = []

        dept_col = rev_map.get("department")
        cat_col = rev_map.get("category")
        amt_col = rev_map.get("budget_amount")
        period_col = rev_map.get("period")

        for _, row in df.iterrows():
            amt = parse_decimal(row.get(amt_col) if amt_col else 0)
            dept = str(row.get(dept_col, "General")).strip() if dept_col else "General"
            cat = str(row.get(cat_col, "Operating")).strip() if cat_col else "Operating"
            period = parse_period(row.get(period_col) if period_col else None)

            entries.append(
                BudgetEntry(
                    department=dept or "General",
                    category=cat or "Operating",
                    budget_amount=amt,
                    period=period,
                )
            )
        return entries

    @staticmethod
    def validate_cash(df: pd.DataFrame, col_map: dict) -> List[CashSnapshot]:
        """Convert cash dataframe to CashSnapshot models."""
        rev_map = {v: k for k, v in col_map.items()}
        snapshots: List[CashSnapshot] = []

        period_col = rev_map.get("period")
        bal_col = rev_map.get("cash_balance")
        inflow_col = rev_map.get("inflows")
        outflow_col = rev_map.get("outflows")

        for _, row in df.iterrows():
            bal = parse_decimal(row.get(bal_col) if bal_col else 0)
            period = parse_period(row.get(period_col) if period_col else None)
            inflows = parse_decimal(row.get(inflow_col) if inflow_col else 0)
            outflows = parse_decimal(row.get(outflow_col) if outflow_col else 0)

            snapshots.append(
                CashSnapshot(
                    period=period,
                    cash_balance=bal,
                    inflows=inflows,
                    outflows=outflows,
                )
            )
        return snapshots

    @staticmethod
    def validate_headcount(df: pd.DataFrame, col_map: dict) -> List[EmployeeRosterItem]:
        """Convert headcount dataframe to EmployeeRosterItem models."""
        rev_map = {v: k for k, v in col_map.items()}
        roster: List[EmployeeRosterItem] = []

        id_col = rev_map.get("employee_id")
        name_col = rev_map.get("name")
        dept_col = rev_map.get("department")
        role_col = rev_map.get("role")
        sal_col = rev_map.get("salary")
        status_col = rev_map.get("status")

        for idx, row in df.iterrows():
            salary = parse_decimal(row.get(sal_col) if sal_col else 0)
            emp_id = str(row.get(id_col, f"EMP-{idx+1:03d}")).strip() if id_col else f"EMP-{idx+1:03d}"
            name = str(row.get(name_col, f"Staff Member {idx+1}")).strip() if name_col else f"Staff Member {idx+1}"
            dept = str(row.get(dept_col, "Engineering")).strip() if dept_col else "Engineering"
            role = str(row.get(role_col, "Specialist")).strip() if role_col else "Specialist"
            status = str(row.get(status_col, "Active")).strip().capitalize() if status_col else "Active"

            roster.append(
                EmployeeRosterItem(
                    employee_id=emp_id,
                    name=name,
                    department=dept or "Engineering",
                    role=role or "Specialist",
                    salary=salary,
                    status=status or "Active",
                )
            )
        return roster
