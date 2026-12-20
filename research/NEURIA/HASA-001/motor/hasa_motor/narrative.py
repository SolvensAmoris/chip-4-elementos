"""Artefactos narrativos R: R_src / R_rec / R_elab (§2.1 de v0.4).

Esquema semántico candidato (versionado): los campos son vocabulario
diseñado. La distancia es Hamming ponderada sobre rasgos semánticos;
PROVENANCE NO EXISTE dentro del paquete transmitido ni de la distancia
(la procedencia vive exclusivamente en el ledger externo; control 10).

D3 (declaración): la distancia/retención de este módulo es interna al
motor para contabilidad; el EXTRACTOR EXTERNO de calibración de canales
(§4.1) es un componente distinto y versionado. Ningún operador del agente
importa lógica de medición.
"""

from dataclasses import dataclass, replace

SCHEMA_FIELDS: tuple[str, ...] = (
    "origin", "actor", "event", "cause", "consequence", "prescription", "scope",
)
SCHEMA_VERSION = "R/0.1"

#: Rasgos nucleares (pérdida más grave si se omiten en elaboración).
NUCLEAR_TRAITS: frozenset[str] = frozenset({"cause", "prescription", "scope"})


@dataclass(frozen=True)
class Narrative:
    schema_version: str = SCHEMA_VERSION
    origin: str | None = None
    actor: str | None = None
    event: str | None = None
    cause: str | None = None
    consequence: str | None = None
    prescription: tuple[str, str] | None = None  # (acción, deóntico)
    scope: str | None = None

    def as_payload(self) -> dict:
        """Paquete L^pkg: SOLO campos semánticos + versión. Sin provenance."""
        d = {f: getattr(self, f) for f in SCHEMA_FIELDS}
        d["prescription"] = list(self.prescription) if self.prescription else None
        d["schema_version"] = self.schema_version
        return d

    @classmethod
    def from_payload(cls, payload: dict) -> "Narrative":
        p = dict(payload)
        pres = p.get("prescription")
        p["prescription"] = tuple(pres) if pres else None
        p.pop("schema_version", None)
        return cls(**{k: p.get(k) for k in SCHEMA_FIELDS})

    def traits(self) -> frozenset[tuple[str, str]]:
        """Rasgos semánticos (valores a cadena). Sin provenance."""
        out: set[tuple[str, str]] = set()
        for f in SCHEMA_FIELDS:
            v = getattr(self, f)
            if v is None:
                continue
            if isinstance(v, tuple):
                out.add((f, "\x1f".join(str(x) for x in v)))
            else:
                out.add((f, str(v)))
        return frozenset(out)

    def trait_value(self, field: str) -> str | None:
        v = getattr(self, field)
        if v is None:
            return None
        if isinstance(v, tuple):
            return "\x1f".join(str(x) for x in v)
        return str(v)

    def distance(self, other: "Narrative", weights: dict[str, float] | None = None) -> float:
        """Hamming ponderada sobre campos (cambio total; la dirección se
        reporta aparte, §9 de v0.4). Peso por defecto 1.0; nucleares ×2."""
        w = dict(weights or {})
        total = 0.0
        num = 0.0
        for f in SCHEMA_FIELDS:
            weight = w.get(f, 2.0 if f in NUCLEAR_TRAITS else 1.0)
            total += weight
            if self.trait_value(f) != other.trait_value(f):
                num += weight
        return num / total if total else 0.0

    def dropped_fields(self, other: "Narrative") -> tuple[str, ...]:
        """Campos presentes aquí y ausentes en la elaboración (pérdida)."""
        return tuple(f for f in SCHEMA_FIELDS
                     if self.trait_value(f) is not None
                     and other.trait_value(f) is None)


def mutate_with(narrative: Narrative, field: str, value) -> Narrative:
    """Mutación explícita y versionada (para deriva controlada)."""
    return replace(narrative, **{field: value})