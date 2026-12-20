"""Ledger append-only con cadena SHA-256.

Rol (§13 de v0.4, contrato de sobre de decisión de IS): trazabilidad del
expediente. Cada réplica conserva registro de entregas, acciones, normas,
intervenciones y snapshots con hashes.

Límites declarados (REP != STATE; CLAIM != EVIDENCE != AUTHORIZATION):
la integridad criptográfica acredita correspondencia del artefacto con el
contenido hasheado; NO acredita verdad, autoría, causalidad ni validez
científica. El ledger no autoriza nada por sí mismo (NO_SELF_AUTHORIZATION).

Inmutable por construcción: `append` solo encadena; no existe API de
borrado ni edición. `tamper` existe EXCLUSIVAMENTE para pruebas adversariales
de detección de corrupción.
"""

import hashlib
import json
from typing import Any

from .taxonomy import Verdict, Result, Reason


def canon(obj: Any) -> str:
    """Serialización canónica: claves ordenadas, sin espacios, UTF-8."""
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def digest(obj: Any) -> str:
    return hashlib.sha256(canon(obj).encode("utf-8")).hexdigest()


class Ledger:
    """Registro append-only con encadenamiento hash."""

    def __init__(self) -> None:
        self._entries: list[dict] = []
        self._index: dict[str, dict] = {}
        self._counter = 0

    @property
    def head_hash(self) -> str:
        return self._entries[-1]["entry_hash"] if self._entries else "GENESIS"

    @property
    def entries(self) -> tuple[dict, ...]:
        return tuple(self._entries)

    def append(self, kind: str, payload: dict, actor: str, step: int) -> dict:
        entry_id = f"E{self._counter:06d}"
        prev = self.head_hash
        body = {"id": entry_id, "kind": kind, "actor": actor, "step": step,
                "payload": payload, "prev_hash": prev}
        entry = dict(body, entry_hash=digest(body))
        self._entries.append(entry)
        self._index[entry_id] = entry
        self._counter += 1
        return entry

    def verify(self) -> Result:
        """Verificación de cadena: contenido == hash declarado, prev enlazado."""
        prev = "GENESIS"
        for e in self._entries:
            body = {k: v for k, v in e.items() if k != "entry_hash"}
            if e["prev_hash"] != prev:
                return Result(Verdict.FAIL, Reason.INVARIANCE_VIOLATED,
                              f"prev_hash roto en {e['id']}", (e["id"],))
            if digest(body) != e["entry_hash"]:
                return Result(Verdict.FAIL, Reason.INVARIANCE_VIOLATED,
                              f"entry_hash no coincide en {e['id']}", (e["id"],))
            prev = e["entry_hash"]
        return Result(Verdict.PASS, None,
                      f"cadena íntegra: {len(self._entries)} entradas", ())

    # --- Exclusivamente para pruebas adversariales ---
    def tamper(self, entry_id: str, key: str, value: Any) -> None:
        """Corrompe una entrada SIN rehashear. Solo pruebas de detección."""
        self._index[entry_id][key] = value

    def snapshot(self) -> str:
        return self.head_hash