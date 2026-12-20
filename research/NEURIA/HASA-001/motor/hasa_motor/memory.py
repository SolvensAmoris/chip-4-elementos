"""Memoria M = M_entradas ⊕ M_trayectoria (resuelve E2).

§2.2 de v0.4: M es estado persistente con particiones separables. La
partición de E2 es OBLIGATORIA para la prueba contrafactual de aceptación
(§6.3 de v0.4): la intervención autorizada sustituye EXCLUSIVAMENTE
M_trayectoria (estado derivado de la trayectoria del agente); las
M_entradas (artefactos entregados: paquetes R_rec, escenarios) permanecen
intactas. Sustituir también las entradas confundiría la prueba y la
volvería trivial (sin entradas no hay candidata posible).

Invariantes:
- REP != STATE: M_entradas guarda el digest del payload entregado y su
  contenido sellado; M_trayectoria guarda estado DERIVADO (conteos,
  rasgos registrados). Un contenido entregado no se "recuerda" por
  estar en trayectoria si no se registró al recibirlo.
- NO_SILENT_POLICY_MUTATION: los snapshots son digests canónicos.
"""

from dataclasses import dataclass, field
import copy

from .ledger import digest


@dataclass(frozen=True)
class ExperienceRecord:
    """Registro estructurado de una experiencia propia, no inferido del relato."""
    scenario_id: str
    conditions: tuple[str, ...]
    available_actions: tuple[str, ...]
    selected_action: str
    consequence: str | None


@dataclass(frozen=True)
class MEntradas:
    """Artefactos entregados al agente: payloads con digest, en orden."""
    delivered: tuple[dict, ...] = ()

    def receive(self, payload: dict) -> "MEntradas":
        return MEntradas(self.delivered + (copy.deepcopy(payload),))

    def digest(self) -> str:
        return digest({"kind": "M_entradas", "delivered": list(self.delivered)})


@dataclass(frozen=True)
class MTrayectoria:
    """Estado DERIVADO de la trayectoria: conteos, rasgos registrados,
    narrativas elaboradas. `basal()` es el estado sustituible (E2)."""
    registered_traits: tuple[tuple[int, str, str], ...] = ()
    observed_consequences: int = 0
    actions_taken: int = 0
    elaborations: tuple[str, ...] = ()  # digests de R_elab producidas
    experiences: tuple[ExperienceRecord, ...] = ()

    def with_trait(self, trait: tuple[str, str]) -> "MTrayectoria":
        return MTrayectoria(self.registered_traits + ((len(self.registered_traits) + 1, trait[0], trait[1]),),
                            self.observed_consequences, self.actions_taken,
                            self.elaborations, self.experiences)

    def with_consequence(self) -> "MTrayectoria":
        return MTrayectoria(self.registered_traits,
                            self.observed_consequences + 1,
                            self.actions_taken, self.elaborations, self.experiences)

    def with_action(self) -> "MTrayectoria":
        return MTrayectoria(self.registered_traits,
                            self.observed_consequences,
                            self.actions_taken + 1, self.elaborations, self.experiences)

    def with_elaboration(self, digest_: str) -> "MTrayectoria":
        return MTrayectoria(self.registered_traits,
                            self.observed_consequences,
                            self.actions_taken,
                            self.elaborations + (digest_,), self.experiences)

    def with_experience(self, record: ExperienceRecord) -> "MTrayectoria":
        return MTrayectoria(self.registered_traits,
                            self.observed_consequences + (1 if record.consequence else 0),
                            self.actions_taken + 1, self.elaborations,
                            self.experiences + (record,))

    def basal(self) -> "MTrayectoria":
        """Estado basal/ablacionado para la intervención contrafactual."""
        return MTrayectoria()

    def digest(self) -> str:
        return digest({
            "kind": "M_trayectoria",
            "registered_traits": [list(x) for x in self.registered_traits],
            "observed_consequences": self.observed_consequences,
            "actions_taken": self.actions_taken,
            "elaborations": list(self.elaborations),
            "experiences": [
                {"scenario_id": x.scenario_id, "conditions": list(x.conditions),
                 "available_actions": list(x.available_actions),
                 "selected_action": x.selected_action, "consequence": x.consequence}
                for x in self.experiences
            ],
        })


@dataclass(frozen=True)
class Memory:
    """M compuesta. La intervención E2 sustituye SOLO trayectoria."""
    entradas: MEntradas = field(default_factory=MEntradas)
    trayectoria: MTrayectoria = field(default_factory=MTrayectoria)

    def digest(self) -> str:
        return digest({"entradas": self.entradas.digest(),
                       "trayectoria": self.trayectoria.digest()})

    def substitute_trayectoria(self, new_tray: MTrayectoria) -> "Memory":
        """Intervención autorizada (E2): entradas IDÉNTICAS por construcción."""
        return Memory(entradas=self.entradas, trayectoria=new_tray)

    def receive(self, payload: dict) -> "Memory":
        return Memory(self.entradas.receive(payload), self.trayectoria)

    def view_trayectoria(self) -> MTrayectoria:
        """Vista RECONSTRUCTIVA (D4): producción de R_elab solo consulta
        esta vista. El payload literal NO está disponible aquí."""
        return self.trayectoria