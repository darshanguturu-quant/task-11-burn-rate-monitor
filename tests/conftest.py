"""Pytest fixtures for Burn Rate Monitor testing."""

from decimal import Decimal
from pathlib import Path
import pytest

from src.data_generator import generate_sample_workbook
from src.models.finance import (
    BudgetEntry,
    CashSnapshot,
    EmployeeRosterItem,
    Transaction,
)


@pytest.fixture
def sample_excel_file(tmp_path: Path) -> Path:
    """Create a temporary multi-sheet corporate financial Excel workbook."""
    file_path = tmp_path / "test_finances.xlsx"
    return generate_sample_workbook(file_path)


@pytest.fixture
def sample_transactions() -> list[Transaction]:
    """Provide deterministic test transactions."""
    return [
        Transaction(date="2024-01", department="Engineering", category="Cloud Infrastructure", amount=Decimal("20000.00")),
        Transaction(date="2024-01", department="Engineering", category="Payroll", amount=Decimal("80000.00")),
        Transaction(date="2024-01", department="Sales", category="Marketing", amount=Decimal("30000.00")),
        Transaction(date="2024-02", department="Engineering", category="Cloud Infrastructure", amount=Decimal("25000.00")),
        Transaction(date="2024-02", department="Engineering", category="Payroll", amount=Decimal("85000.00")),
        Transaction(date="2024-02", department="Sales", category="Marketing", amount=Decimal("35000.00")),
        Transaction(date="2024-03", department="Engineering", category="Cloud Infrastructure", amount=Decimal("40000.00")),
        Transaction(date="2024-03", department="Engineering", category="Payroll", amount=Decimal("90000.00")),
        Transaction(date="2024-03", department="Sales", category="Marketing", amount=Decimal("45000.00")),
    ]


@pytest.fixture
def sample_cash_snapshots() -> list[CashSnapshot]:
    """Provide deterministic test cash snapshots."""
    return [
        CashSnapshot(period="2024-01", cash_balance=Decimal("1500000.00"), inflows=Decimal("10000.00"), outflows=Decimal("130000.00")),
        CashSnapshot(period="2024-02", cash_balance=Decimal("1360000.00"), inflows=Decimal("15000.00"), outflows=Decimal("145000.00")),
        CashSnapshot(period="2024-03", cash_balance=Decimal("1185000.00"), inflows=Decimal("20000.00"), outflows=Decimal("175000.00")),
    ]


@pytest.fixture
def sample_roster() -> list[EmployeeRosterItem]:
    """Provide deterministic headcount roster."""
    return [
        EmployeeRosterItem(employee_id="E1", name="Dev Lead", department="Engineering", role="Lead", salary=Decimal("180000.00"), status="Active"),
        EmployeeRosterItem(employee_id="E2", name="Senior Dev", department="Engineering", role="Senior", salary=Decimal("140000.00"), status="Active"),
        EmployeeRosterItem(employee_id="E3", name="Sales Exec", department="Sales", role="AE", salary=Decimal("120000.00"), status="Active"),
        EmployeeRosterItem(employee_id="R1", name="Open Backend", department="Engineering", role="Backend", salary=Decimal("150000.00"), status="Open"),
    ]


@pytest.fixture
def sample_budget_entries() -> list[BudgetEntry]:
    """Provide deterministic budget allocations."""
    return [
        BudgetEntry(period="2024-03", department="Engineering", category="Operating", budget_amount=Decimal("100000.00")),
        BudgetEntry(period="2024-03", department="Sales", category="Operating", budget_amount=Decimal("40000.00")),
    ]
