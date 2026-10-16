"""Tests for Excel ingestion, column cleaning, schema mapping, and validation."""

from decimal import Decimal
from pathlib import Path
import pandas as pd
import pytest

from src.ingestion.excel_loader import ExcelLoader, classify_sheet_type
from src.ingestion.schema_mapper import SchemaMapper, clean_column_name
from src.ingestion.validator import DataValidator, parse_decimal, parse_period


def test_clean_column_name():
    assert clean_column_name("Base Salary ($USD)") == "base_salary_usd"
    assert clean_column_name("  Total Spend -- Net ") == "total_spend_net"
    assert clean_column_name(None) == ""


def test_parse_decimal():
    assert parse_decimal("$1,234.50") == Decimal("1234.50")
    assert parse_decimal("(5,000.00)") == Decimal("-5000.00")
    assert parse_decimal("150000") == Decimal("150000.00")
    assert parse_decimal(None) == Decimal("0.00")
    assert parse_decimal("invalid") == Decimal("0.00")
    assert parse_decimal(45.678) == Decimal("45.68")


def test_parse_period():
    assert parse_period("2024-03-15") == "2024-03"
    assert parse_period("2024/01/20") == "2024-01"
    assert parse_period("2024-02") == "2024-02"
    assert parse_period(pd.Timestamp("2024-05-01")) == "2024-05"
    assert parse_period(None) == "Unknown"


def test_classify_sheet_type():
    assert classify_sheet_type("Operating Actuals 2024") == "actuals"
    assert classify_sheet_type("Q1 Budget Plan") == "budget"
    assert classify_sheet_type("Cash & Treasury Balance") == "cash"
    assert classify_sheet_type("Employee Headcount Roster") == "headcount"
    assert classify_sheet_type("Random Notes") is None


def test_schema_mapper_cache_lookup(tmp_path: Path):
    cache_file = tmp_path / "cache.json"
    cache_file.write_text('{"actuals": {"amount": ["spend", "cost"]}}', encoding="utf-8")
    mapper = SchemaMapper(cache_path=cache_file)

    res = mapper.map_columns("actuals", ["cost", "spend"])
    assert res == {"cost": "amount", "spend": "amount"}


def test_schema_mapper_fuzzy_match(tmp_path: Path):
    cache_file = tmp_path / "cache.json"
    cache_file.write_text('{"actuals": {"amount": ["total_spend"]}}', encoding="utf-8")
    mapper = SchemaMapper(cache_path=cache_file)

    # "total_spends" is close to "total_spend"
    res = mapper.map_columns("actuals", ["total_spends"])
    assert res.get("total_spends") == "amount"


def test_excel_loader_full_workbook(sample_excel_file: Path):
    loader = ExcelLoader()
    financials = loader.load_workbook(sample_excel_file)

    assert len(financials.transactions) > 0
    assert len(financials.budget_entries) > 0
    assert len(financials.cash_snapshots) > 0
    assert len(financials.headcount_roster) > 0
    assert "2024-03" in financials.periods_present
    assert financials.sheet_names_mapped["actuals"] == "Actuals"
