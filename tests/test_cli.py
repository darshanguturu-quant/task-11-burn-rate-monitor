"""End-to-end integration tests for Typer CLI commands."""

from pathlib import Path
from typer.testing import CliRunner
from src.main import app

runner = CliRunner()


def test_cli_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Enterprise Burn Rate Monitor" in result.stdout


def test_cli_sample_data(tmp_path: Path):
    target = tmp_path / "custom_finances.xlsx"
    result = runner.invoke(app, ["sample-data", "--output", str(target)])
    assert result.exit_code == 0
    assert target.exists()


def test_cli_analyze_and_exports(tmp_path: Path):
    excel_file = tmp_path / "finances.xlsx"
    json_out = tmp_path / "report.json"
    md_out = tmp_path / "report.md"
    audit_log = tmp_path / "audit.json"

    # First generate data
    runner.invoke(app, ["sample-data", "--output", str(excel_file)])

    # Run analyze
    result = runner.invoke(
        app,
        [
            "analyze",
            "--file",
            str(excel_file),
            "--export-json",
            str(json_out),
            "--export-md",
            str(md_out),
            "--audit-log",
            str(audit_log),
            "--no-llm",
        ],
    )
    assert result.exit_code == 0
    assert json_out.exists()
    assert md_out.exists()
    assert audit_log.exists()

    # Now verify audit
    verify_res = runner.invoke(app, ["verify-audit", "--audit-log", str(audit_log)])
    assert verify_res.exit_code == 0
    assert "AUDIT VERIFICATION PASSED" in verify_res.stdout


def test_cli_verify_audit_missing_file(tmp_path: Path):
    missing_file = tmp_path / "non_existent.json"
    result = runner.invoke(app, ["verify-audit", "--audit-log", str(missing_file)])
    assert result.exit_code == 1
