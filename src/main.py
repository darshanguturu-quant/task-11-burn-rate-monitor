"""Main CLI Entrypoint for Burn Rate Monitor & Financial Intelligence Agent."""

import sys
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from decimal import Decimal
import os
from typing import Optional
import typer
from rich.console import Console

from src.alerts.rule_evaluator import RuleAlertEvaluator
from src.audit.ledger import AuditLedger
from src.config import Settings
from src.data_generator import generate_sample_workbook
from src.engine.consolidator import FinanceEngine
from src.ingestion.excel_loader import ExcelLoader
from src.llm.claude_runner import ClaudeRunner
from src.llm.narrative import NarrativeSynthesizer
from src.models.audit import AuditEventType
from src.reporting.json_export import export_json_report
from src.reporting.markdown_export import generate_markdown_report
from src.reporting.terminal_view import render_dashboard

app = typer.Typer(
    name="burn-rate-monitor",
    help="Enterprise Burn Rate Monitor with Deterministic Finance Engine and Thin LLM Layer.",
    add_completion=False,
)
console = Console()


@app.command()
def analyze(
    file: Path = typer.Option(
        Path("data/sample_finances.xlsx"),
        "--file",
        "-f",
        help="Path to corporate financial Excel workbook.",
    ),
    period: Optional[str] = typer.Option(
        None,
        "--period",
        "-p",
        help="Target accounting period (e.g. '2024-03'). Defaults to latest available.",
    ),
    config_file: Optional[Path] = typer.Option(
        None,
        "--config",
        "-c",
        help="Path to custom alerts and assumptions YAML configuration.",
    ),
    cash_override: Optional[float] = typer.Option(
        None,
        "--cash-override",
        help="Explicitly override current liquid cash balance for scenario modeling.",
    ),
    no_llm: bool = typer.Option(
        False,
        "--no-llm",
        help="Force deterministic fallback and bypass Claude CLI calls.",
    ),
    export_json: Optional[Path] = typer.Option(
        None,
        "--export-json",
        help="Path to save machine-readable JSON analysis payload.",
    ),
    export_md: Optional[Path] = typer.Option(
        None,
        "--export-md",
        help="Path to save C-level executive Markdown report.",
    ),
    audit_log: Path = typer.Option(
        Path("data/audit_ledger.json"),
        "--audit-log",
        help="Path to append-only SHA-256 audit ledger file.",
    ),
    quiet: bool = typer.Option(
        False,
        "--quiet",
        help="Suppress rich terminal dashboard rendering.",
    ),
) -> None:
    """Ingest financial Excel data, calculate vitals deterministically, and evaluate alerts."""
    # Auto-generate sample dataset if default requested and absent
    if str(file) == "data/sample_finances.xlsx" and not file.exists():
        console.print("[dim]Generating sample corporate financial model in data/sample_finances.xlsx...[/dim]")
        generate_sample_workbook(file)

    if not file.exists():
        console.print(f"[bold red]Error: Financial workbook '{file}' does not exist.[/bold red]")
        raise typer.Exit(code=1)

    # 1. Initialize settings & audit ledger
    settings = Settings(config_file) if config_file else Settings()
    ledger = AuditLedger(audit_log)

    # 2. Ingest Excel workbook
    claude_runner = ClaudeRunner() if not no_llm else None
    loader = ExcelLoader()
    financials = loader.load_workbook(file, llm_runner=claude_runner)

    ledger.record_event(
        event_type=AuditEventType.FILE_INGESTION,
        details={
            "file_path": str(file),
            "file_size_bytes": file.stat().st_size,
            "sheets_mapped": financials.sheet_names_mapped,
            "periods_detected": financials.periods_present,
            "transaction_count": len(financials.transactions),
            "budget_entry_count": len(financials.budget_entries),
            "headcount_roster_count": len(financials.headcount_roster),
        },
    )

    # 3. Deterministic Financial Calculations
    engine = FinanceEngine(settings=settings)
    override_cash = Decimal(str(cash_override)) if cash_override is not None else None
    summary = engine.run(
        financials=financials,
        target_period=period,
        override_cash_balance=override_cash,
    )

    ledger.record_event(
        event_type=AuditEventType.CALCULATION_EXECUTED,
        details={
            "period": summary.period,
            "gross_burn": float(summary.burn_metrics.current_gross_burn),
            "net_burn": float(summary.burn_metrics.current_net_burn),
            "runway_months": summary.runway_metrics.runway_months_point_in_time,
            "loaded_monthly_headcount": float(summary.headcount_metrics.loaded_monthly_payroll),
            "total_budget_variance": float(summary.variance_analysis.total_variance_amount),
            "assumptions": summary.assumptions,
        },
    )

    # 4. Evaluate Rule Alerts
    alert_evaluator = RuleAlertEvaluator(settings=settings)
    alerts = alert_evaluator.evaluate(summary)

    for alert in alerts:
        ledger.record_event(
            event_type=AuditEventType.ALERT_TRIGGERED,
            details=alert.model_dump(),
        )

    # 5. Narrative Synthesis
    synthesizer = NarrativeSynthesizer(runner=claude_runner)
    narrative = synthesizer.generate_variance_narrative(summary)

    # 6. Render Terminal Dashboard
    if not quiet:
        render_dashboard(
            summary=summary,
            alerts=alerts,
            narrative=narrative,
            console=console,
        )

    # 7. Exports
    if export_json:
        export_json_report(summary, alerts, narrative, output_path=export_json)
        console.print(f"[bold green][OK] JSON analysis exported to:[/] {export_json}")

    if export_md:
        generate_markdown_report(summary, alerts, narrative, output_path=export_md)
        console.print(f"[bold green][OK] Markdown executive report exported to:[/] {export_md}")

    ledger.record_event(
        event_type=AuditEventType.REPORT_GENERATED,
        details={
            "period": summary.period,
            "alerts_count": len(alerts),
            "json_exported": bool(export_json),
            "markdown_exported": bool(export_md),
        },
    )


@app.command()
def verify_audit(
    audit_log: Path = typer.Option(
        Path("data/audit_ledger.json"),
        "--audit-log",
        "-a",
        help="Path to audit ledger file to verify.",
    ),
) -> None:
    """Verify cryptographic SHA-256 hash chaining of the audit ledger."""
    if not audit_log.exists():
        console.print(f"[bold yellow]Audit ledger file not found at '{audit_log}'.[/bold yellow]")
        raise typer.Exit(code=1)

    ledger = AuditLedger(audit_log)
    is_valid, msg = ledger.verify_chain()

    if is_valid:
        console.print(f"[bold green][OK] AUDIT VERIFICATION PASSED:[/] {msg}")
    else:
        console.print(f"[bold red][FAIL] AUDIT VERIFICATION FAILED:[/] {msg}")
        raise typer.Exit(code=2)


@app.command()
def sample_data(
    output: Path = typer.Option(
        Path("data/sample_finances.xlsx"),
        "--output",
        "-o",
        help="Path to write sample Excel workbook.",
    ),
) -> None:
    """Generate realistic corporate multi-sheet financial model."""
    res = generate_sample_workbook(output)
    console.print(f"[bold green][OK] Sample financial workbook created at:[/] {res}")


def main():
    if sys.platform == "win32" and hasattr(sys.stdout, "buffer"):
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    app()


if __name__ == "__main__":
    main()
