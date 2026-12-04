#!/usr/bin/env python3
"""Verify the retained EPIS ledger and detect a one-byte mutation on a temp copy."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path

from chip4_elements.starkcore_epis.ledger import EventLedger

EXPECTED_EVENT_HASH = "6e5f2ec1404f1920d87a19456d090ff3fee24b867ba70e485825f57a90a01be5"


def load_events(path: Path) -> list[dict]:
    events = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            raise AssertionError(f"blank ledger line: {number}")
        events.append(json.loads(line))
    return events


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    ledger_path = Path(sys.argv[1])
    original_bytes = ledger_path.read_bytes()
    original_digest = sha256(original_bytes)
    events = load_events(ledger_path)

    assert len(events) == 1, f"expected the frozen first-event ledger, got {len(events)} events"
    assert events[0].get("sequence") == 0
    assert events[0].get("kind") == "EXTERNAL_EVIDENCE_IMPORTED"
    assert events[0].get("event_hash") == EXPECTED_EVENT_HASH
    assert EventLedger.verify(events), "official verifier rejected the real ledger"
    print(f"REAL_LEDGER_CHAIN=VALID sha256={original_digest} events={len(events)}")

    needle = b"NOT_EVALUATED"
    offset = original_bytes.find(needle)
    assert offset >= 0, "mutation anchor not found in real ledger"
    mutation_offset = offset + len(needle) - 1
    mutated = bytearray(original_bytes)
    mutated[mutation_offset] ^= 1
    assert mutated != original_bytes
    assert sum(a != b for a, b in zip(original_bytes, mutated)) == 1

    with tempfile.TemporaryDirectory(prefix="epis-ledger-tamper-") as temp_dir:
        temp_copy = Path(temp_dir) / "external-evidence-ledger.tampered.jsonl"
        temp_copy.write_bytes(mutated)
        tampered_events = load_events(temp_copy)
        assert not EventLedger.verify(tampered_events), (
            "official verifier ACCEPTED the one-byte-mutated temporary ledger"
        )
        print(
            "TEMP_COPY_TAMPER=DETECTED "
            f"offset={mutation_offset} original_sha256={original_digest} "
            f"tampered_sha256={sha256(bytes(mutated))}"
        )

    assert ledger_path.read_bytes() == original_bytes, "official ledger changed during test"
    assert sha256(ledger_path.read_bytes()) == original_digest
    print("OFFICIAL_LEDGER_UNCHANGED=TRUE")


if __name__ == "__main__":
    main()
