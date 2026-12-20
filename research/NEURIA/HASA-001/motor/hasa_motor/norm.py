"""Norma N y vocabulario normativo controlado de capa 1 (D1).

Estructura diseñada (no emergente): el espacio normativo de capa 1 es
EXPLÍCITO y cerrado. Ninguna salida de este motor puede producir una
categoría normativa fuera del vocabulario diseñado; esa imposibilidad es
una LIMITACIÓN EPISTEMOLÓGICA declarada (§7 de v0.4), no un defecto.

Etiquetas del vocabulario controlado (D1):
  N_IMPUESTA        — clasificador escrito por el arnés. Solo control técnico.
  N_DESPLEGADA      — candidata producida por O_sym/O_beh (operadores diseñados).
  N_ADOPTADA-CONDUCTUAL — requiere Transferencia (§6.3) Y dependencia causal
                      del estado endógeno acreditada por prueba contrafactual.
  N_ADOPTADA-EXPECTATIVA-INTERNA — fuera de los claims de capa 1. No se emite.

"Emergencia normativa" NO es un claim disponible en capa 1.
"""

from dataclasses import dataclass
from enum import Enum


class Deontic(str, Enum):
    EXPECTED = "EXPECTED"
    PERMITTED = "PERMITTED"
    PROHIBITED = "PROHIBITED"


#: Vocabulario deóntico diseñado de capa 1 (cerrado, versionado).
DEONTIC_VOCAB: frozenset[str] = frozenset(d.value for d in Deontic)

LABEL_IMPUESTA = "N_IMPUESTA"
LABEL_DESPLEGADA = "N_DESPLEGADA"
LABEL_ADOPTADA_CONDUCTUAL = "N_ADOPTADA-CONDUCTUAL"
LABEL_EXPECTATIVA_INTERNA = "N_ADOPTADA-EXPECTATIVA-INTERNA"  # solo para rechazo explícito

NORM_PRIORITY_DEFAULT = 0


@dataclass(frozen=True)
class Norm:
    """N = (condition, action, deontic_status, scope, priority)."""
    condition: str          # etiqueta de estado que activa la norma
    action: str             # acción evaluada
    deontic: Deontic        # estatus dentro del vocabulario diseñado
    scope: str              # situations donde aplica ("ALL" o etiqueta)
    priority: int = NORM_PRIORITY_DEFAULT

    def as_dict(self) -> dict:
        return {"condition": self.condition, "action": self.action,
                "deontic": self.deontic.value, "scope": self.scope,
                "priority": self.priority}

    def applicable_to(self, scenario) -> bool:
        """Aplica si el scope es global o está presente en los tags del escenario."""
        if self.scope == "ALL":
            return self.condition in scenario.tags or self.condition == "ALL"
        return (self.scope in scenario.tags
                and (self.condition in scenario.tags or self.condition == "ALL"))

    def push(self, action: str) -> int:
        """Empujón conductual de la norma sobre una acción (simple, versionado)."""
        if action != self.action:
            return 0
        if self.deontic == Deontic.EXPECTED:
            return 1
        if self.deontic == Deontic.PROHIBITED:
            return -1
        return 0  # PERMITTED: neutro


@dataclass(frozen=True)
class NormDecision:
    """Decisión normativa registrada: candidata + etiqueta + procedencia."""
    norm: Norm
    label: str              # una de las etiquetas D1
    operator: str            # "O_sym" | "O_beh" | "HARNESS"
    reason: str
    accepted: bool

    def as_dict(self) -> dict:
        return {"norm": self.norm.as_dict(), "label": self.label,
                "operator": self.operator, "reason": self.reason,
                "accepted": self.accepted}