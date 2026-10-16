"""Configuration manager for Burn Rate Monitor."""

import json
import os
from pathlib import Path
from typing import Any, Dict
import yaml

from src.models.audit import CalculationAssumptions

# Paths relative to project root
BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"
DEFAULT_ALERTS_CONFIG_PATH = CONFIG_DIR / "alerts_config.yaml"
DEFAULT_SCHEMA_CACHE_PATH = CONFIG_DIR / "schema_cache.json"


class Settings:
    """Application settings and rule thresholds loader."""

    def __init__(self, config_path: Path = DEFAULT_ALERTS_CONFIG_PATH):
        self.config_path = Path(config_path)
        self.claude_key: str = os.getenv("CLAUDE_KEY", "")
        self.raw_config: Dict[str, Any] = self._load_config()
        self.assumptions: CalculationAssumptions = self._parse_assumptions()

    def _load_config(self) -> Dict[str, Any]:
        if not self.config_path.exists():
            return {
                "assumptions": {
                    "benefits_multiplier": 0.20,
                    "rolling_window_months": 3,
                    "currency_symbol": "$",
                },
                "rules": {
                    "runway": {"critical_threshold_months": 6.0, "warning_threshold_months": 12.0},
                    "budget_variance": {
                        "warning_pct": 10.0,
                        "warning_min_amount": 10000.0,
                        "critical_pct": 20.0,
                        "critical_min_amount": 25000.0,
                    },
                    "headcount_concentration": {"warning_ratio": 0.70, "critical_ratio": 0.85},
                    "burn_acceleration": {"warning_pct": 15.0, "critical_pct": 30.0},
                },
            }
        with open(self.config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}

    def _parse_assumptions(self) -> CalculationAssumptions:
        raw_assumptions = self.raw_config.get("assumptions", {})
        return CalculationAssumptions(
            benefits_multiplier=float(raw_assumptions.get("benefits_multiplier", 0.20)),
            rolling_window_months=int(raw_assumptions.get("rolling_window_months", 3)),
            currency_symbol=str(raw_assumptions.get("currency_symbol", "$")),
        )

    @property
    def rules(self) -> Dict[str, Any]:
        return self.raw_config.get("rules", {})


def load_schema_cache(cache_path: Path = DEFAULT_SCHEMA_CACHE_PATH) -> Dict[str, Any]:
    """Load persistent schema cache JSON."""
    if not cache_path.exists():
        return {}
    try:
        with open(cache_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_schema_cache(data: Dict[str, Any], cache_path: Path = DEFAULT_SCHEMA_CACHE_PATH) -> None:
    """Save persistent schema cache JSON atomically."""
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
