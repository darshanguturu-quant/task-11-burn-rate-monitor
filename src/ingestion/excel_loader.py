"""Multi-sheet Excel workbook ingestion engine."""

from pathlib import Path
from typing import Any, Dict, List, Optional
import openpyxl
import pandas as pd

from src.ingestion.schema_mapper import SchemaMapper
from src.ingestion.validator import DataValidator
from src.models.finance import (
    ConsolidatedFinancials,
    Transaction,
    BudgetEntry,
    CashSnapshot,
    EmployeeRosterItem,
)


def classify_sheet_type(sheet_name: str) -> Optional[str]:
    """Determine the semantic domain of a sheet based on its name."""
    s = sheet_name.strip().lower()
    if any(k in s for k in ["actual", "expense", "tx", "transact", "spend", "cost"]):
        return "actuals"
    if any(k in s for k in ["budget", "plan", "forecast", "target", "allocat"]):
        return "budget"
    if any(k in s for k in ["cash", "bank", "balance", "treasury", "liquidity"]):
        return "cash"
    if any(k in s for k in ["headcount", "roster", "payroll", "employee", "people", "staff"]):
        return "headcount"
    return None


class ExcelLoader:
    """Loads and standardizes multi-sheet corporate financial Excel workbooks."""

    def __init__(self, mapper: Optional[SchemaMapper] = None):
        self.mapper = mapper or SchemaMapper()
        self.validator = DataValidator()

    def load_workbook(
        self,
        filepath: Path,
        llm_runner: Optional[Any] = None,
    ) -> ConsolidatedFinancials:
        """Parse, map, and validate an entire Excel workbook."""
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Financial workbook not found at: {path}")

        excel_file = pd.ExcelFile(path, engine="openpyxl")
        sheet_names = excel_file.sheet_names

        transactions: List[Transaction] = []
        budget_entries: List[BudgetEntry] = []
        cash_snapshots: List[CashSnapshot] = []
        headcount_roster: List[EmployeeRosterItem] = []
        sheet_mapping: Dict[str, str] = {}
        all_periods: set = set()

        # Categorize and parse sheets
        for name in sheet_names:
            sheet_type = classify_sheet_type(name)
            if not sheet_type:
                continue

            sheet_mapping[sheet_type] = name
            df = excel_file.parse(name)
            # Remove entirely empty rows/columns
            df = df.dropna(how="all").dropna(axis=1, how="all")
            if df.empty:
                continue

            col_map = self.mapper.map_columns(
                sheet_type=sheet_type,
                raw_columns=[str(c) for c in df.columns],
                llm_runner=llm_runner,
            )

            if sheet_type == "actuals":
                txs = self.validator.validate_actuals(df, col_map)
                transactions.extend(txs)
                for tx in txs:
                    if tx.date and tx.date != "Unknown":
                        all_periods.add(tx.date)

            elif sheet_type == "budget":
                bgts = self.validator.validate_budget(df, col_map)
                budget_entries.extend(bgts)
                for bgt in bgts:
                    if bgt.period and bgt.period != "Unknown":
                        all_periods.add(bgt.period)

            elif sheet_type == "cash":
                snaps = self.validator.validate_cash(df, col_map)
                cash_snapshots.extend(snaps)
                for snap in snaps:
                    if snap.period and snap.period != "Unknown":
                        all_periods.add(snap.period)

            elif sheet_type == "headcount":
                headcount_roster.extend(self.validator.validate_headcount(df, col_map))

        # Sort chronological periods
        sorted_periods = sorted(list(all_periods))

        return ConsolidatedFinancials(
            transactions=transactions,
            budget_entries=budget_entries,
            cash_snapshots=cash_snapshots,
            headcount_roster=headcount_roster,
            periods_present=sorted_periods,
            sheet_names_mapped=sheet_mapping,
        )
