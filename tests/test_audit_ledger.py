"""Tests for cryptographic SHA-256 audit ledger hash chaining and tampering detection."""

from pathlib import Path
from src.audit.ledger import AuditLedger
from src.models.audit import AuditEventType


def test_audit_ledger_chain_and_persistence(tmp_path: Path):
    ledger_file = tmp_path / "test_ledger.json"
    ledger = AuditLedger(ledger_file)

    e1 = ledger.record_event(
        event_type=AuditEventType.FILE_INGESTION,
        details={"file": "budget.xlsx", "rows": 100},
    )
    e2 = ledger.record_event(
        event_type=AuditEventType.CALCULATION_EXECUTED,
        details={"burn_rate": 120000.0, "runway": 14.5},
    )

    assert e1.sequence_id == 1
    assert e1.previous_hash == AuditLedger.GENESIS_HASH
    assert e2.sequence_id == 2
    assert e2.previous_hash == e1.event_hash

    # Verify chain
    is_valid, msg = ledger.verify_chain()
    assert is_valid
    assert "2 audit ledger blocks verified" in msg

    # Reload from disk
    ledger_reloaded = AuditLedger(ledger_file)
    assert len(ledger_reloaded.events) == 2
    is_valid_reloaded, _ = ledger_reloaded.verify_chain()
    assert is_valid_reloaded


def test_audit_ledger_detects_payload_tampering(tmp_path: Path):
    ledger_file = tmp_path / "tampered_ledger.json"
    ledger = AuditLedger(ledger_file)

    ledger.record_event(
        event_type=AuditEventType.CALCULATION_EXECUTED,
        details={"burn_rate": 100000.0},
    )
    ledger.record_event(
        event_type=AuditEventType.CALCULATION_EXECUTED,
        details={"burn_rate": 150000.0},
    )

    # Maliciously modify the first block's payload
    ledger.events[0].details["burn_rate"] = 50000.0

    is_valid, err_msg = ledger.verify_chain()
    assert not is_valid
    assert "Tampered payload detected at sequence 1" in err_msg


def test_audit_ledger_detects_hash_link_tampering(tmp_path: Path):
    ledger_file = tmp_path / "tampered_link_ledger.json"
    ledger = AuditLedger(ledger_file)

    ledger.record_event(event_type=AuditEventType.FILE_INGESTION, details={"step": 1})
    ledger.record_event(event_type=AuditEventType.FILE_INGESTION, details={"step": 2})

    # Tamper with previous_hash of block 2
    ledger.events[1].previous_hash = "f" * 64

    is_valid, err_msg = ledger.verify_chain()
    assert not is_valid
    assert "Broken hash chain at sequence 2" in err_msg
