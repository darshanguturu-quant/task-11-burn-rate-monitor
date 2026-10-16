"""Alert models for Burn Rate Monitor."""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class AlertSeverity(str, Enum):
    CRITICAL = "CRITICAL"
    WARNING = "WARNING"
    INFO = "INFO"


class AlertCategory(str, Enum):
    RUNWAY = "RUNWAY"
    BUDGET_VARIANCE = "BUDGET_VARIANCE"
    HEADCOUNT = "HEADCOUNT"
    BURN_ACCELERATION = "BURN_ACCELERATION"


class TriggeredAlert(BaseModel):
    """An instantiated alert triggered by rule evaluation."""
    id: str
    category: AlertCategory
    severity: AlertSeverity
    title: str
    message: str
    metric_name: str
    metric_value: str
    threshold: str
    target_entity: Optional[str] = None
    recommended_action: str
