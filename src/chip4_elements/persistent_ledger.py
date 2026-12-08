"""Durable SQLite-backed EPIS EventLedger for documentary imports."""
from __future__ import annotations

from contextlib import closing
from copy import deepcopy
import json
from pathlib import Path
import sqlite3

from .documentary_adapter import DocumentaryEventLedger
from .starkcore_epis.ledger import EventLedger, event_digest


class SQLiteDocumentaryEventLedger(DocumentaryEventLedger):
    """Transactional, hash-chained ledger persisted in SQLite.

    Each append obtains a write lock, verifies the existing chain, then inserts
    exactly one next event in the same transaction. This is local durability,
    not a signature, trusted timestamp, or remote replication.
    """

    def __init__(self, database_path: str | Path):
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS events ("
                "sequence INTEGER PRIMARY KEY, event_json TEXT NOT NULL)"
            )
            connection.commit()
        self._read_verified_events()

    def _connect(self):
        connection = sqlite3.connect(self.database_path, timeout=30, isolation_level=None)
        connection.execute("PRAGMA busy_timeout = 30000")
        return connection

    def _read_verified_events(self):
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT event_json FROM events ORDER BY sequence"
            ).fetchall()
        try:
            events = [json.loads(row[0]) for row in rows]
        except (TypeError, json.JSONDecodeError) as exc:
            raise ValueError("LEDGER_STORAGE_CORRUPT_JSON") from exc
        if not EventLedger.verify(events):
            raise ValueError("LEDGER_HASH_CHAIN_INVALID")
        return events

    @property
    def events(self):
        return tuple(deepcopy(self._read_verified_events()))

    def append(self, *, actor_id: str, role: str, kind: str, payload: dict) -> dict:
        if kind != "DOCUMENTARY_CASE_IMPORTED":
            raise ValueError("el ledger documental solo admite DOCUMENTARY_CASE_IMPORTED")
        if not all(isinstance(value, str) and value.strip() for value in (actor_id, role, kind)):
            raise ValueError("actor_id, role y kind deben ser textos no vacíos")
        if not isinstance(payload, dict):
            raise TypeError("payload debe ser un objeto")
        with self._connect() as connection:
            connection.execute("BEGIN IMMEDIATE")
            rows = connection.execute(
                "SELECT event_json FROM events ORDER BY sequence"
            ).fetchall()
            try:
                events = [json.loads(row[0]) for row in rows]
            except (TypeError, json.JSONDecodeError) as exc:
                connection.rollback()
                raise ValueError("LEDGER_STORAGE_CORRUPT_JSON") from exc
            if not EventLedger.verify(events):
                connection.rollback()
                raise ValueError("LEDGER_HASH_CHAIN_INVALID")
            previous_hash = events[-1]["event_hash"] if events else "0" * 64
            body = {
                "sequence": len(events),
                "actor_id": actor_id,
                "role": role,
                "kind": kind,
                "payload": deepcopy(payload),
                "previous_hash": previous_hash,
            }
            sealed = {**body, "event_hash": event_digest(body)}
            encoded = json.dumps(
                sealed, sort_keys=True, ensure_ascii=False, separators=(",", ":")
            )
            connection.execute(
                "INSERT INTO events(sequence, event_json) VALUES (?, ?)",
                (sealed["sequence"], encoded),
            )
            connection.commit()
            return deepcopy(sealed)

    def to_jsonl(self):
        return "".join(
            json.dumps(event, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n"
            for event in self.events
        )
