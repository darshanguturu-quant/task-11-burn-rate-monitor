"""JSON Export generator for machine-readable financial analysis payloads."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from src.engine.consolidator import FinancialSummary
from src.models.alerts import TriggeredAlert


def export_json_report(
    summary: FinancialSummary,
    alerts: List[TriggeredAlert],
    narrative: str,
    output_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Serialize full financial report to JSON."""
    payload = summary.to_dict()
    payload["alerts"] = [a.model_dump() for a in alerts]
    payload["executive_narrative"] = narrative

    if output_path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, default=str)

    return payload
