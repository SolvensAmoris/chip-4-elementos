"""Deterministic append-only event ledger with a SHA-256 hash chain.

The chain detects edits relative to the retained sequence. It is not a
signature, trusted timestamp, or proof that an event is true.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json


def canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def event_digest(event_without_hash: dict) -> str:
    return hashlib.sha256(canonical_bytes(event_without_hash)).hexdigest()


class EventLedger:
    """Append-only in-memory event sequence; callers receive defensive copies."""

    def __init__(self) -> None:
        self._events: list[dict] = []

    @property
    def events(self) -> tuple[dict, ...]:
        return tuple(deepcopy(self._events))

    def append(self, *, actor_id: str, role: str, kind: str, payload: dict) -> dict:
        if not all(isinstance(value, str) and value.strip() for value in (actor_id, role, kind)):
            raise ValueError("actor_id, role y kind deben ser textos no vacíos")
        if not isinstance(payload, dict):
            raise TypeError("payload debe ser un objeto")
        previous_hash = self._events[-1]["event_hash"] if self._events else "0" * 64
        body = {
            "sequence": len(self._events),
            "actor_id": actor_id,
            "role": role,
            "kind": kind,
            "payload": deepcopy(payload),
            "previous_hash": previous_hash,
        }
        sealed = {**body, "event_hash": event_digest(body)}
        self._events.append(sealed)
        return deepcopy(sealed)

    def to_jsonl(self) -> str:
        return "".join(
            json.dumps(event, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n"
            for event in self._events
        )

    @staticmethod
    def verify(events) -> bool:
        previous_hash = "0" * 64
        for expected_sequence, event in enumerate(events):
            if not isinstance(event, dict):
                return False
            if set(event) != {
                "sequence", "actor_id", "role", "kind", "payload",
                "previous_hash", "event_hash",
            }:
                return False
            if event["sequence"] != expected_sequence or event["previous_hash"] != previous_hash:
                return False
            body = {key: value for key, value in event.items() if key != "event_hash"}
            try:
                expected_hash = event_digest(body)
            except (TypeError, ValueError):
                return False
            if event["event_hash"] != expected_hash:
                return False
            previous_hash = event["event_hash"]
        return True
