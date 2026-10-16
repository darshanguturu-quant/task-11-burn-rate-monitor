"""Financial domain models for Burn Rate Monitor."""

from decimal import Decimal
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, ConfigDict


class BaseFinanceModel(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)


class Transaction(BaseFinanceModel):
    """Individual actual expenditure record."""
    date: str
    department: str
    category: str
    amount: Decimal = Field(ge=0)
    description: Optional[str] = ""


class BudgetEntry(BaseFinanceModel):
    """Budgeted expenditure allocation."""
    department: str
    category: str
    budget_amount: Decimal = Field(ge=0)
    period: str


class CashSnapshot(BaseFinanceModel):
    """Cash position snapshot for a given reporting period."""
    period: str
    cash_balance: Decimal = Field(ge=0)
    inflows: Decimal = Field(default=Decimal("0.00"), ge=0)
    outflows: Decimal = Field(default=Decimal("0.00"), ge=0)


class EmployeeRosterItem(BaseFinanceModel):
    """Headcount roster line item."""
    employee_id: str
    name: str
    department: str
    role: str
    salary: Decimal = Field(ge=0)  # Annual base salary
    start_date: Optional[str] = None
    status: str = Field(default="Active")  # Active, Open, Terminated


class BurnRateMetrics(BaseFinanceModel):
    """Deterministic burn rate calculations."""
    period: str
    current_gross_burn: Decimal
    current_net_burn: Decimal
    rolling_gross_burn: Decimal
    rolling_net_burn: Decimal
    mom_gross_burn_change_pct: Optional[float] = None
    mom_net_burn_change_pct: Optional[float] = None
    inflows: Decimal = Decimal("0.00")


class RunwayMetrics(BaseFinanceModel):
    """Deterministic cash runway projections."""
    current_cash_balance: Decimal
    runway_months_point_in_time: float
    runway_months_rolling_avg: float
    runway_months_defensive: float  # Zero revenue assumption
    is_cash_flow_positive: bool
    formatted_runway: str


class HeadcountMetrics(BaseFinanceModel):
    """Deterministic headcount cost calculations."""
    total_active_employees: int
    total_open_requisitions: int
    annual_base_payroll: Decimal
    monthly_base_payroll: Decimal
    loaded_monthly_payroll: Decimal
    loaded_annual_payroll: Decimal
    headcount_gross_burn_ratio: float
    department_headcounts: Dict[str, int]
    department_loaded_monthly: Dict[str, Decimal]
    open_roles_monthly_run_rate_impact: Decimal


class VarianceItem(BaseFinanceModel):
    """Variance line item comparing Budget vs Actual."""
    entity_type: str  # 'department' or 'category'
    name: str
    budgeted: Decimal
    actual: Decimal
    variance_amount: Decimal  # actual - budgeted
    variance_pct: float       # (actual - budgeted) / budgeted * 100
    status: str               # 'FAVORABLE', 'UNFAVORABLE', 'ON_TRACK', 'UNBUDGETED'


class VarianceAnalysis(BaseFinanceModel):
    """Comprehensive budget vs actual variance collection."""
    period: str
    department_variances: List[VarianceItem]
    category_variances: List[VarianceItem]
    total_budget: Decimal
    total_actual: Decimal
    total_variance_amount: Decimal
    total_variance_pct: float
    unfavorable_count: int


class ConsolidatedFinancials(BaseFinanceModel):
    """Consolidated financial dataset loaded from workbook."""
    transactions: List[Transaction]
    budget_entries: List[BudgetEntry]
    cash_snapshots: List[CashSnapshot]
    headcount_roster: List[EmployeeRosterItem]
    periods_present: List[str]
    sheet_names_mapped: Dict[str, str]
