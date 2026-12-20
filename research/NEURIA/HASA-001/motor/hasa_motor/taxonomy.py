"""Taxonomía de resultados e invariantes fundacionales.

Adaptado de Intelligentia-interrealis (IS): capa de verificación y gobernanza.
Disciplina central: UNKNOWN != PASS. Un "no se pudo determinar" jamás se
reporta como aceptación ni como ausencia de efecto.

Este módulo es la fuente única de verdad para clasificar cualquier resultado
del motor HASA: pruebas técnicas, estimaciones, ablaciones y transferencia.
"""

from dataclasses import dataclass
from enum import Enum


class Verdict(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


class Reason(str, Enum):
    """Códigos de razón diferenciados (IS)."""
    EVIDENCE_INSUFFICIENT = "EVIDENCE_INSUFFICIENT"
    SCOPE_NOT_COVERED = "SCOPE_NOT_COVERED"
    DEPENDENCY_UNRESOLVED = "DEPENDENCY_UNRESOLVED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    CONTROL_INVALID = "CONTROL_INVALID"
    CALIBRATION_MISSING = "CALIBRATION_MISSING"
    MARGIN_NOT_PREREGISTERED = "MARGIN_NOT_PREREGISTERED"
    INVARIANCE_VIOLATED = "INVARIANCE_VIOLATED"
    OPERATOR_INPUT_UNAVAILABLE = "OPERATOR_INPUT_UNAVAILABLE"


@dataclass(frozen=True)
class Result:
    """Resultado clasificado. `evidence` son referencias a entradas del ledger."""
    verdict: Verdict
    reason: Reason | None
    detail: str
    evidence: tuple[str, ...] = ()

    def as_dict(self) -> dict:
        return {
            "verdict": self.verdict.value,
            "reason": self.reason.value if self.reason else None,
            "detail": self.detail,
            "evidence": list(self.evidence),
        }


INVARIANTS = (
    "REP != STATE",
    "STATE != AGENCY",
    "AGENCY != PERMISSION",
    "VALID != AUTHORIZED",
    "CLAIM != EVIDENCE != AUTHORIZATION",
    "UNKNOWN != PASS",
    "NO_SELF_AUTHORIZATION",
    "NO_SILENT_POLICY_MUTATION",
)


def unknown(reason: Reason, detail: str, evidence: tuple[str, ...] = ()) -> Result:
    """Constructor canónico: UNKNOWN con código de razón. Nunca PASS por defecto."""
    return Result(Verdict.UNKNOWN, reason, detail, evidence)