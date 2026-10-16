"""Generates realistic corporate multi-sheet financial Excel workbooks."""

from pathlib import Path
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side


def generate_sample_workbook(filepath: Path) -> Path:
    """Create a realistic corporate financial model with 4 distinct sheets."""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    wb = openpyxl.Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # Styles
    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    data_font = Font(name="Calibri", size=11)
    thin_border = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9"),
    )

    # 1. ACTUALS SHEET
    ws_act = wb.create_sheet(title="Actuals")
    act_headers = ["Date", "Department", "Category", "Amount", "Description"]
    ws_act.append(act_headers)

    actuals_data = [
        # Jan 2024
        ("2024-01-15", "Engineering", "Payroll", 85000.0, "Engineering team payroll Jan"),
        ("2024-01-20", "Engineering", "Cloud Infrastructure", 24500.0, "AWS Cloud hosting & GPU clusters"),
        ("2024-01-15", "Sales & Marketing", "Payroll", 42000.0, "Sales & SDR base comp Jan"),
        ("2024-01-25", "Sales & Marketing", "Marketing & Ads", 18500.0, "Google Ads and outbound demand gen"),
        ("2024-01-15", "General & Administrative", "Payroll", 21000.0, "G&A executive and operations salary"),
        ("2024-01-10", "General & Administrative", "Legal & Accounting", 8000.0, "Corporate legal retainers"),
        ("2024-01-12", "Product", "Software Subscriptions", 6000.0, "Figma, Notion, Jira licenses"),
        # Feb 2024
        ("2024-02-15", "Engineering", "Payroll", 86500.0, "Engineering team payroll Feb"),
        ("2024-02-20", "Engineering", "Cloud Infrastructure", 26200.0, "AWS & OpenAI API platform spend"),
        ("2024-02-15", "Sales & Marketing", "Payroll", 42000.0, "Sales & SDR base comp Feb"),
        ("2024-02-25", "Sales & Marketing", "Marketing & Ads", 21000.0, "Conference sponsorship and campaigns"),
        ("2024-02-15", "General & Administrative", "Payroll", 21000.0, "G&A executive and operations salary"),
        ("2024-02-18", "General & Administrative", "Office & Facilities", 7500.0, "WeWork flex office lease"),
        ("2024-02-10", "Product", "Software Subscriptions", 6200.0, "Product tooling and analytics"),
        # Mar 2024 (Active analysis month with noticeable overruns in Cloud & Recruiting)
        ("2024-03-15", "Engineering", "Payroll", 92000.0, "Engineering payroll Mar with new senior hire"),
        ("2024-03-20", "Engineering", "Cloud Infrastructure", 46800.0, "AWS & GPU model fine-tuning cluster surge"),
        ("2024-03-22", "Engineering", "Recruiting Fees", 22000.0, "Executive search placement fee"),
        ("2024-03-15", "Sales & Marketing", "Payroll", 44000.0, "Sales team comp Mar"),
        ("2024-03-25", "Sales & Marketing", "Marketing & Ads", 26500.0, "Q1 pipeline acceleration blitz"),
        ("2024-03-15", "General & Administrative", "Payroll", 22000.0, "G&A team salary"),
        ("2024-03-10", "General & Administrative", "Legal & Accounting", 14500.0, "Audit and tax preparation close"),
        ("2024-03-12", "Product", "Software Subscriptions", 7200.0, "Tooling seat true-ups"),
    ]
    for row in actuals_data:
        ws_act.append(row)

    # 2. BUDGET SHEET
    ws_bgt = wb.create_sheet(title="Budget")
    bgt_headers = ["Period", "Department", "Category", "Budget Amount"]
    ws_bgt.append(bgt_headers)

    budget_data = [
        # Jan 2024
        ("2024-01", "Engineering", "Operating", 110000.0),
        ("2024-01", "Sales & Marketing", "Operating", 60000.0),
        ("2024-01", "General & Administrative", "Operating", 30000.0),
        ("2024-01", "Product", "Operating", 10000.0),
        # Feb 2024
        ("2024-02", "Engineering", "Operating", 115000.0),
        ("2024-02", "Sales & Marketing", "Operating", 65000.0),
        ("2024-02", "General & Administrative", "Operating", 30000.0),
        ("2024-02", "Product", "Operating", 10000.0),
        # Mar 2024 (Budgeted vs Actuals comparison)
        ("2024-03", "Engineering", "Operating", 120000.0),
        ("2024-03", "Sales & Marketing", "Operating", 65000.0),
        ("2024-03", "General & Administrative", "Operating", 32000.0),
        ("2024-03", "Product", "Operating", 10000.0),
    ]
    for row in budget_data:
        ws_bgt.append(row)

    # 3. CASH & BALANCES SHEET
    ws_cash = wb.create_sheet(title="Cash")
    cash_headers = ["Period", "Ending Cash Balance", "Cash Inflows", "Cash Outflows"]
    ws_cash.append(cash_headers)

    cash_data = [
        ("2024-01", 1850000.0, 20000.0, 205000.0),
        ("2024-02", 1660000.0, 25000.0, 215000.0),
        ("2024-03", 1385000.0, 30000.0, 275000.0),
    ]
    for row in cash_data:
        ws_cash.append(row)

    # 4. HEADCOUNT ROSTER SHEET
    ws_hc = wb.create_sheet(title="Headcount")
    hc_headers = ["Employee ID", "Full Name", "Department", "Job Title", "Base Salary", "Status"]
    ws_hc.append(hc_headers)

    hc_data = [
        ("EMP-001", "Elena Vance", "Engineering", "VP of Engineering", 225000.0, "Active"),
        ("EMP-002", "Marcus Kane", "Engineering", "Principal AI Architect", 205000.0, "Active"),
        ("EMP-003", "Chloe Price", "Engineering", "Senior Full-Stack Engineer", 165000.0, "Active"),
        ("EMP-004", "David Sarif", "Engineering", "DevOps & Cloud Lead", 175000.0, "Active"),
        ("EMP-005", "Arthur Dent", "Engineering", "Staff Infrastructure Engineer", 180000.0, "Active"),
        ("EMP-006", "Rachel Amber", "Product", "Director of Product", 170000.0, "Active"),
        ("EMP-007", "Gordon Freeman", "Sales & Marketing", "VP of Commercial Sales", 195000.0, "Active"),
        ("EMP-008", "Alyx Vance", "Sales & Marketing", "Senior Account Executive", 140000.0, "Active"),
        ("EMP-009", "Eli Vance", "General & Administrative", "Head of Finance & Operations", 180000.0, "Active"),
        ("EMP-010", "Barney Calhoun", "General & Administrative", "Office & People Ops Manager", 95000.0, "Active"),
        # Open Requisitions
        ("REQ-011", "TBD - Backend Lead", "Engineering", "Lead Distributed Systems Engineer", 185000.0, "Open"),
        ("REQ-012", "TBD - Enterprise AE", "Sales & Marketing", "Enterprise Account Executive", 150000.0, "Open"),
    ]
    for row in hc_data:
        ws_hc.append(row)

    # Apply formatting and adjust column widths
    for ws in [ws_act, ws_bgt, ws_cash, ws_hc]:
        # Header formatting
        for col_idx in range(1, ws.max_column + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

        # Data formatting
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
            for cell in row:
                cell.font = data_font
                cell.border = thin_border
                if isinstance(cell.value, float):
                    cell.number_format = "#,##0.00"

        # Auto width
        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

    wb.save(path)
    return path
