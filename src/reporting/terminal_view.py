"""Rich visual terminal dashboard for Burn Rate Monitor."""

from typing import List
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from src.engine.consolidator import FinancialSummary
from src.models.alerts import AlertSeverity, TriggeredAlert


def render_dashboard(
    summary: FinancialSummary,
    alerts: List[TriggeredAlert],
    narrative: str,
    console: Console = None,
) -> None:
    """Print an executive-ready financial dashboard to the terminal."""
    con = console or Console()
    sym = summary.assumptions.get("currency_symbol", "$")
    burn = summary.burn_metrics
    runway = summary.runway_metrics
    hc = summary.headcount_metrics
    var = summary.variance_analysis

    # 1. Header Banner
    con.print()
    con.print(
        Panel.fit(
            f"[bold cyan]AIntropy Burn Rate Monitor[/bold cyan] [dim]|[/dim] "
            f"[bold white]Financial Intelligence & Runway Engine[/bold white]\n"
            f"[dim]Reporting Period: [bold green]{summary.period}[/bold green] | "
            f"Method: [bold yellow]{summary.assumptions.get('calculation_method')}[/bold yellow][/dim]",
            border_style="cyan",
        )
    )

    # 2. Executive KPI Cards
    kpi_table = Table(show_header=True, header_style="bold magenta", expand=True)
    kpi_table.add_column("Metric", style="bold white")
    kpi_table.add_column("Current Period", justify="right")
    kpi_table.add_column("Rolling / Baseline", justify="right")
    kpi_table.add_column("Trend / Status", justify="center")

    # Runway
    runway_status = "[bold green]HEALTHY[/bold green]"
    if runway.runway_months_point_in_time <= 6.0 and not runway.is_cash_flow_positive:
        runway_status = "[bold red]CRITICAL[/bold red]"
    elif runway.runway_months_point_in_time <= 12.0 and not runway.is_cash_flow_positive:
        runway_status = "[bold yellow]WARNING[/bold yellow]"

    kpi_table.add_row(
        "Cash Runway",
        runway.formatted_runway,
        f"{sym}{runway.current_cash_balance:,.2f} liquid cash",
        runway_status,
    )

    # Gross & Net Burn
    kpi_table.add_row(
        "Gross Burn Rate",
        f"{sym}{burn.current_gross_burn:,.2f}",
        f"3-Mo Avg: {sym}{burn.rolling_gross_burn:,.2f}",
        f"[dim]{burn.period}[/dim]",
    )

    mom_text = (
        f"[bold red]+{burn.mom_net_burn_change_pct:.1f}%[/bold red]"
        if (burn.mom_net_burn_change_pct and burn.mom_net_burn_change_pct > 0)
        else (
            f"[bold green]{burn.mom_net_burn_change_pct:.1f}%[/bold green]"
            if burn.mom_net_burn_change_pct is not None
            else "N/A"
        )
    )
    kpi_table.add_row(
        "Net Burn Rate",
        f"{sym}{burn.current_net_burn:,.2f}",
        f"3-Mo Avg: {sym}{burn.rolling_net_burn:,.2f}",
        f"MoM: {mom_text}",
    )

    # Headcount Spend
    hc_ratio = hc.headcount_gross_burn_ratio * 100
    hc_status = "[bold yellow]HIGH[/bold yellow]" if hc_ratio >= 70.0 else "[bold green]NORMAL[/bold green]"
    kpi_table.add_row(
        "Headcount Cost",
        f"{sym}{hc.loaded_monthly_payroll:,.2f}/mo",
        f"{hc.total_active_employees} Active ({hc.total_open_requisitions} Open)",
        f"{hc_ratio:.1f}% of Burn ({hc_status})",
    )

    # Budget Variance Total
    tot_var_style = "[bold red]" if var.total_variance_amount > 0 else "[bold green]"
    kpi_table.add_row(
        "Total Budget Variance",
        f"{tot_var_style}{'+' if var.total_variance_amount > 0 else ''}{sym}{var.total_variance_amount:,.2f}[/]",
        f"Actual {sym}{var.total_actual:,.2f} / Bgt {sym}{var.total_budget:,.2f}",
        f"{tot_var_style}{'+' if var.total_variance_pct > 0 else ''}{var.total_variance_pct:.1f}%[/]",
    )

    con.print(Panel(kpi_table, title="[bold white]Executive KPI Summary[/bold white]", border_style="blue"))

    # 3. Departmental Budget vs Actual Variance Table
    var_table = Table(show_header=True, header_style="bold cyan", expand=True)
    var_table.add_column("Department", style="bold white")
    var_table.add_column("Budget", justify="right")
    var_table.add_column("Actual", justify="right")
    var_table.add_column("Variance ($)", justify="right")
    var_table.add_column("Variance (%)", justify="right")
    var_table.add_column("Status", justify="center")

    for d in var.department_variances:
        status_tag = "[bold green]FAVORABLE[/bold green]"
        amt_style = "[green]"
        if d.status == "UNBUDGETED":
            status_tag = "[bold red]UNBUDGETED[/bold red]"
            amt_style = "[bold red]"
        elif d.status == "UNFAVORABLE":
            status_tag = "[bold yellow]UNFAVORABLE[/bold yellow]"
            amt_style = "[bold yellow]"
        elif d.status == "ON_TRACK":
            status_tag = "[dim]ON TRACK[/dim]"
            amt_style = "[dim]"

        sign = "+" if d.variance_amount > 0 else ""
        var_table.add_row(
            d.name,
            f"{sym}{d.budgeted:,.2f}",
            f"{sym}{d.actual:,.2f}",
            f"{amt_style}{sign}{sym}{d.variance_amount:,.2f}[/]",
            f"{amt_style}{sign}{d.variance_pct:.1f}%[/]",
            status_tag,
        )

    con.print(Panel(var_table, title="[bold white]Departmental Budget vs. Actual Variance[/bold white]", border_style="cyan"))

    # 4. Triggered Rule Alerts
    if alerts:
        alert_content = Text()
        for idx, a in enumerate(alerts, 1):
            sev_color = "red" if a.severity == AlertSeverity.CRITICAL else "yellow"
            alert_content.append(f"{idx}. [{a.severity.value}] ", style=f"bold {sev_color}")
            alert_content.append(f"{a.title}: ", style="bold white")
            alert_content.append(f"{a.message}\n", style="white")
            alert_content.append(f"   Action: {a.recommended_action}\n\n", style="dim italic")

        con.print(
            Panel(
                alert_content,
                title=f"[bold red]Triggered Financial Alerts ({len(alerts)})[/bold red]",
                border_style="red" if any(a.severity == AlertSeverity.CRITICAL for a in alerts) else "yellow",
            )
        )

    # 5. Executive Narrative
    con.print(
        Panel(
            narrative,
            title="[bold green]Executive Variance Narrative & Analysis[/bold green]",
            border_style="green",
        )
    )
    con.print()
