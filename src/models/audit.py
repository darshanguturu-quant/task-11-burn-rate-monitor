"""Audit and traceability models for Burn Rate Monitor."""

from enum import Enum
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class AuditEventType(str, Enum):
    FILE_INGESTION = "FILE_INGESTION"
    SCHEMA_MAPPING = "SCHEMA_MAPPING"
    CALCULATION_EXECUTED = "CALCULATION_EXECUTED"
    ALERT_TRIGGERED = "ALERT_TRIGGERED"
    REPORT_GENERATED = "REPORT_GENERATED"


class CalculationAssumptions(BaseModel):
    """Explicitly recorded assumptions governing all financial calculations."""
    benefits_multiplier: float = Field(default=0.20, description="Loaded benefits multiplier")
    rolling_window_months: int = Field(default=3, description="Months in moving average")
    currency_symbol: str = Field(default="$", description="Reporting currency symbol")
    notes: Optional[str] = "Standard GAAP operating cash burn assumptions"


class AuditEvent(BaseModel):
    """Tamper-evident audit ledger record with SHA-256 chain."""
    sequence_id: int
    timestamp: str
    event_type: AuditEventType
    details: Dict[str, Any]
    previous_hash: str
    event_hash: str
