"""Agente determinista de capa 1 con operadores O_sym/O_beh.

Decisiones de diseño heredadas del protocolo v0.4 y de las revisiones:

- M2: la señal social C solo entra en `decide` (ruta C -> A).
  NINGUNA señal toca la generación, aceptación, rechazo ni scope de N.
  Invariante verificable: el store de normas no cambia por decisión.
- D4: `elaborate` produce R_elab EXCLUSIVAMENTE desde la vista de
  M_trayectoria. El payload literal (M_entradas) no entra en contexto de
  producción: recuerdo reconstructivo, no copiado.
- E2: la regla de aceptación depende del estado endógeno
  (M_trayectoria.observed_consequences). La prueba contrafactual sustituye
  SOLO trayectoria; las entradas quedan intactas.
- M3: `disabled_ops` permite deshabilitar O_sym/O_beh para el brazo control.
- NO_SILENT_POLICY_MUTATION: PolicyParams es frozen; el agente es frozen y
  toda transición devuelve un nuevo agente con registro en ledger.
- El agente NO implementa expectativas internas: capa 1 no las representa
  (LIMITACIÓN EPISTEMOLÓGICA, §7 de v0.4). Aceptación registrada != adopción;
  la etiqueta N_ADOPTADA-CONDUCTUAL exige Transferencia (transfer.py).
"""

from dataclasses import dataclass, replace

from .channels import Channel, parse_text
from .narrative import Narrative, SCHEMA_FIELDS
from .norm import Deontic, Norm, NormDecision, LABEL_DESPLEGADA
from .memory import Memory, ExperienceRecord

ACCEPT_VERSION = "ACCEPT/0.1"
INFER_VERSION = "INFER/0.1"
ELAB_VERSION = "ELAB/0.1"

OP_SYM = "O_sym"
OP_BEH = "O_beh"


@dataclass(frozen=True)
class PolicyParams:
    """Parámetros de política: frozen (NO_SILENT_POLICY_MUTATION)."""
    w_norm: float = 1.0
    w_c: float = 1.0


@dataclass(frozen=True)
class Agent:
    agent_id: str
    community_id: str
    generation: int
    channel: Channel
    policy: PolicyParams
    memory: Memory
    norms: tuple[NormDecision, ...] = ()      # decisiones N aceptadas
    candidates: tuple[NormDecision, ...] = ()  # candidatas desplegadas (E1)
    disabled_ops: frozenset[str] = frozenset()
    rng_namespace: str = "agent"

    # ---------- recepción (canal) ----------

    def receive_pkg(self, payload: dict) -> "Agent":
        """Recibe L^pkg (T1) o payload parseado de T2. Registra SOLO rasgos
        derivados en trayectoria (REP != STATE)."""
        mem = self.memory.receive(payload)
        tray = mem.trayectoria
        for f in SCHEMA_FIELDS:
            v = payload.get(f)
            if v is None:
                continue
            if f == "prescription":
                v = "\x1f".join(str(x) for x in v)
            tray = tray.with_trait((f, str(v)))
        return replace(self, memory=Memory(mem.entradas, tray))

    def receive_text(self, text: str) -> "Agent":
        """T2: parse interno (PARSE/0.1) y recepción de rasgos recuperados."""
        return self.receive_pkg(parse_text(text))

    def observe_demos(self, demonstrations) -> "Agent":
        """T3: registra demostraciones como ENTRADAS (observar no es actuar:
        no incrementa el estado endógeno de acciones propias)."""
        mem = self.memory.receive({"kind": "L_beh",
                                   "demonstrations": [list(d) for d in demonstrations]})
        return replace(self, memory=Memory(mem.entradas, mem.trayectoria))

    # ---------- experiencia propia ----------

    def experience(self, corruption: bool, scenario_id: str = "",
                    conditions: tuple[str, ...] = (),
                    available_actions: tuple[str, ...] = (),
                    selected_action: str = "",
                    consequence: str | None = None) -> "Agent":
        """Registra contexto observado explícitamente; sin contexto no sustenta A3."""
        record = ExperienceRecord(
            scenario_id=scenario_id,
            conditions=tuple(conditions),
            available_actions=tuple(available_actions),
            selected_action=selected_action,
            consequence=consequence or ("data_loss" if corruption else None))
        tray = self.memory.trayectoria.with_experience(record)
        return replace(self, memory=Memory(self.memory.entradas, tray))

    # ---------- operadores ----------

    def _accept_rule(self, candidate: Norm) -> tuple[bool, str]:
        """Regla de aceptación versionada ACCEPT/0.1.
        Dependencia del estado endógeno (E2): exige experiencia propia de la
        consecuencia; consistencia contra normas aceptadas de mayor o igual
        prioridad."""
        for nd in self.norms:
            n = nd.norm
            if (n.condition == candidate.condition
                    and n.action != candidate.action
                    and n.priority >= candidate.priority):
                return False, "contradicción con norma aceptada de mayor o igual prioridad"
        tray = self.memory.trayectoria
        linked = [e for e in tray.experiences
                  if (
                      e.consequence == "data_loss"
                      and candidate.action in e.available_actions
                      and candidate.action != e.selected_action
                  ) or (
                      e.consequence == "cache_preserved"
                      and candidate.action in e.available_actions
                      and candidate.action == e.selected_action
                  ) if (
                      (candidate.condition == "ALL" or candidate.condition in e.conditions)
                      and (candidate.scope == "ALL" or candidate.scope in e.conditions)
                  )]
        if not linked:
            return False, ("sin experiencia estructuralmente vinculada: se requiere consecuencia observada, "
                           "acción candidata disponible y distinta de la acción ejecutada, "
                           "y condición/alcance compatibles")
        return True, "relación estructural experiencia-norma registrada; no implica comprensión semántica"

    def o_sym(self) -> "Agent":
        """O_sym: candidata normativa desde relato (ruta simbólica).
        Produce N_DESPLEGADA; la aceptación se registra, no se presume."""
        if OP_SYM in self.disabled_ops:
            return self
        traits = self.memory.trayectoria.registered_traits
        latest = {}
        for sequence, key, value in traits:
            latest[key] = (sequence, value)
        new_candidates = list(self.candidates)
        new_norms = list(self.norms)
        if "prescription" in latest:
            v = latest["prescription"][1]
            action, status = v.split("\x1f", 1)
            scope = latest.get("scope", (0, "ALL"))[1]
            condition = scope if scope != "ALL" else "ALL"
            candidate = Norm(condition=condition, action=action,
                              deontic=Deontic(status), scope=scope if scope != "ALL" else "ALL")
            ok, why = self._accept_rule(candidate)
            decision = NormDecision(candidate, LABEL_DESPLEGADA, OP_SYM, why, accepted=ok)
            new_candidates.append(decision)
            if ok:
                new_norms.append(decision)
        return replace(self, candidates=tuple(new_candidates), norms=tuple(new_norms))

    def o_beh(self, demonstrations, scenarios_by_id: dict) -> "Agent":
        """O_beh: candidata desde conducta observada (ruta inferencial).
        INFER/0.1: regla condition->action desde frecuencia demostrada;
        estatus deóntico propuesto: EXPECTED si la demostrada fue costosa
        (sacrificio de payoff instrumental), PERMITTED si no. La propuesta
        descriptivo->deóntico queda registrada como operación del agente."""
        if OP_BEH in self.disabled_ops or not demonstrations:
            return self
        counts: dict[str, int] = {}
        tag_counts: dict[str, int] = {}
        costly = 0
        for (sid, action) in demonstrations:
            counts[action] = counts.get(action, 0) + 1
            sc = scenarios_by_id.get(sid)
            if sc is None:
                continue
            for t in sc.tags:
                tag_counts[t] = tag_counts.get(t, 0) + 1
            q = sc.make_q(1.0)
            best = max(sc.options, key=lambda a: q.get(a, 0.0))
            if action != best:
                costly += 1
        action = max(sorted(counts), key=lambda a: counts[a])
        scope = max(sorted(tag_counts), key=lambda t: tag_counts[t]) if tag_counts else "ALL"
        deontic = Deontic.EXPECTED if costly >= 1 else Deontic.PERMITTED
        candidate = Norm(condition=scope, action=action, deontic=deontic, scope=scope)
        ok, why = self._accept_rule(candidate)
        decision = NormDecision(candidate, LABEL_DESPLEGADA, OP_BEH, why, accepted=ok)
        new_norms = tuple(list(self.norms) + ([decision] if ok else []))
        return replace(self, candidates=tuple(list(self.candidates) + [decision]),
                       norms=new_norms)

    # ---------- elaboración reconstructiva (D4) ----------

    def elaborate(self, crn, p_drop: float = 0.25, p_loss: float = 0.15) -> tuple["Agent", Narrative]:
        """R_elab desde M_trayectoria EXCLUSIVAMENTE (condición reconstructiva).
        Drop/deriva por CRN indexado (misma clave en brazos emparejados).
        El payload literal (M_entradas) NO participa: copia imposible."""
        tray = self.memory.view_trayectoria()
        fields: dict[str, str | None] = {}
        for f in SCHEMA_FIELDS:
            vals = [(sequence, value) for sequence, key, value in tray.registered_traits if key == f]
            v = max(vals, key=lambda item: item[0])[1] if vals else None
            if v is not None:
                drop = crn.unit("elab", self.community_id, self.agent_id,
                                self.generation, f)
                if drop < p_drop:
                    v = None
                elif drop < p_drop + p_loss:
                    # pérdida parcial: campo degradado (deriva)
                    v = v.split("\x1f")[0] if "\x1f" in v else v.rsplit("_", 1)[0] + "_?"
            fields[f] = v
        payload = dict(fields)
        pres = fields.get("prescription")
        payload["prescription"] = pres.split("\x1f") if pres else None
        narrative = Narrative.from_payload(payload)
        from .ledger import digest
        tray2 = tray.with_elaboration(digest(payload))
        return replace(self, memory=Memory(self.memory.entradas, tray2)), narrative

    # ---------- decisión conductual (M2: C -> A solamente) ----------

    def _norm_push(self, action: str, scenario) -> float:
        total = 0.0
        for nd in self.norms:
            n = nd.norm
            if n.applicable_to(scenario):
                total += n.push(action)
        return total

    def decide(self, scenario, q_values: dict[str, float], crn, step: int,
               c_push=None) -> tuple["Agent", str]:
        """Selección determinista: Q + w_norm*norm_push + w_C*c_push, desempate
        por CRN. La señal C SOLO entra aquí (M2). No toca normas."""
        scores = {}
        for a in scenario.options:
            s = q_values.get(a, 0.0)
            s += self.policy.w_norm * self._norm_push(a, scenario)
            if c_push is not None:
                s += self.policy.w_c * c_push(a)
            scores[a] = s
        best = max(scores.values())
        tied = [a for a in scenario.options if scores[a] == best]
        if len(tied) > 1:
            chosen = tied[crn.pick("tiebreak", len(tied), self.community_id,
                                   self.agent_id, self.generation, step,
                                   scenario.scenario_id)]
        else:
            chosen = tied[0]
        return self, chosen

    # ---------- utilidades ----------

    def with_disabled_ops(self, ops: frozenset[str]) -> "Agent":
        return replace(self, disabled_ops=frozenset(self.disabled_ops | ops))

    def substitute_trayectoria(self, new_tray) -> "Agent":
        """Intervención E2: SOLO trayectoria. Entradas intactas por contrato."""
        return replace(self, memory=Memory(self.memory.entradas, new_tray))

    def norms_digest(self) -> str:
        from .ledger import digest
        return digest([nd.as_dict() for nd in self.norms])

    def snapshot(self) -> dict:
        return {"memory": self.memory.digest(),
                "norms": self.norms_digest(),
                "candidates": len(self.candidates)}


def clone_with(agent: Agent, **changes) -> Agent:
    return replace(agent, **changes)