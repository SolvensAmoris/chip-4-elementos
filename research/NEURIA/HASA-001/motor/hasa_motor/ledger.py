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

v0.1.1 (hallazgo H1 de auditoría): la interfaz pública está aislada por
copias defensivas profundas (`copy.deepcopy`). Ni `entries` (vista) ni el
valor devuelto por `append` comparten objetos mutables con el registro
interno, y el payload se copia AL INGERIRLO: mutar el objeto original
después de `append` no puede alterar el registro. `tamper` sigue mutando
el registro interno real — es su función adversarial, solo para pruebas.
"""

import copy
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
        """Vista con copia defensiva profunda (H1): mutarla no muta el registro."""
        return tuple(copy.deepcopy(e) for e in self._entries)

    def append(self, kind: str, payload: dict, actor: str, step: int) -> dict:
        entry_id = f"E{self._counter:06d}"
        prev = self.head_hash
        # H1: copia defensiva profunda a la ingesta — el llamador no puede
        # mutar el registro vía el payload original después de append.
        payload = copy.deepcopy(payload)
        body = {"id": entry_id, "kind": kind, "actor": actor, "step": step,
                "payload": payload, "prev_hash": prev}
        entry = dict(body, entry_hash=digest(body))
        self._entries.append(entry)
        self._index[entry_id] = entry
        self._counter += 1
        # H1: la entrada devuelta es copia profunda — mutarla no muta el registro.
        return copy.deepcopy(entry)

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