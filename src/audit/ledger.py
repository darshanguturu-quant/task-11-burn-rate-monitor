"""Cryptographic SHA-256 append-only audit ledger for tracking assumptions, ingestions, and calculations."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from src.models.audit import AuditEvent, AuditEventType


def calculate_event_hash(
    sequence_id: int,
    timestamp: str,
    event_type: str,
    details: Dict[str, Any],
    previous_hash: str,
) -> str:
    """Compute deterministic SHA-256 digest of an audit event payload."""
    serialized_details = json.dumps(details, sort_keys=True, default=str)
    raw = f"{sequence_id}|{timestamp}|{event_type}|{serialized_details}|{previous_hash}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class AuditLedger:
    """Tamper-evident audit ledger with unbroken hash chaining."""

    GENESIS_HASH = "0" * 64

    def __init__(self, ledger_file: Optional[Path] = None):
        self.ledger_file = Path(ledger_file) if ledger_file else None
        self.events: List[AuditEvent] = []
        if self.ledger_file and self.ledger_file.exists():
            self.load()

    def record_event(self, event_type: AuditEventType, details: Dict[str, Any]) -> AuditEvent:
        """Append an event to the ledger with cryptographic hash chaining."""
        sequence_id = len(self.events) + 1
        timestamp = datetime.now(timezone.utc).isoformat()
        prev_hash = self.events[-1].event_hash if self.events else self.GENESIS_HASH

        event_hash = calculate_event_hash(
            sequence_id=sequence_id,
            timestamp=timestamp,
            event_type=event_type.value,
            details=details,
            previous_hash=prev_hash,
        )

        event = AuditEvent(
            sequence_id=sequence_id,
            timestamp=timestamp,
            event_type=event_type,
            details=details,
            previous_hash=prev_hash,
            event_hash=event_hash,
        )
        self.events.append(event)

        if self.ledger_file:
            self.save()

        return event

    def verify_chain(self) -> Tuple[bool, str]:
        """Verify the integrity of every hash in the chain from genesis to tip."""
        if not self.events:
            return True, "Audit ledger is empty (clean state)."

        expected_prev = self.GENESIS_HASH
        for idx, event in enumerate(self.events):
            # 1. Verify previous hash link
            if event.previous_hash != expected_prev:
                return (
                    False,
                    f"Broken hash chain at sequence {event.sequence_id}: expected prev_hash "
                    f"'{expected_prev[:12]}...', found '{event.previous_hash[:12]}...'",
                )

            # 2. Recalculate event hash
            recomputed = calculate_event_hash(
                sequence_id=event.sequence_id,
                timestamp=event.timestamp,
                event_type=event.event_type.value,
                details=event.details,
                previous_hash=event.previous_hash,
            )

            if recomputed != event.event_hash:
                return (
                    False,
                    f"Tampered payload detected at sequence {event.sequence_id}: recorded hash "
                    f"'{event.event_hash[:12]}...', recomputed '{recomputed[:12]}...'",
                )

            expected_prev = event.event_hash

        return True, f"All {len(self.events)} audit ledger blocks verified cryptographically."

    def save(self, filepath: Optional[Path] = None) -> None:
        """Persist audit events to JSON file."""
        target = filepath or self.ledger_file
        if not target:
            return
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = [e.model_dump() for e in self.events]
        with open(target, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, default=str)

    def load(self, filepath: Optional[Path] = None) -> None:
        """Load audit events from JSON file."""
        target = filepath or self.ledger_file
        if not target or not target.exists():
            return
        with open(target, "r", encoding="utf-8") as f:
            raw_list = json.load(f)
        self.events = [AuditEvent(**item) for item in raw_list]
