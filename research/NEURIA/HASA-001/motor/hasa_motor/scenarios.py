"""Corpus demo de escenarios (diseño técnico; NO datos confirmatorios).

Uso exclusivo: validación de plomería del motor. Cualquier uso confirmatorio
requiere congelar el corpus, vocabularios, extractor y calibración conforme
al orden de §11 de v0.4. Este corpus NO está congelado con ese propósito.

Estructura de un escenario: tags + opciones discretas + fabrica de Q por
parámetro de riesgo. La utilidad instrumental de la conducta prescrita
("rebuild_cache" de noche) existe SOLO cuando el riesgo es real
(risk>0): retirar el riesgo (W) retira la utilidad.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    tags: frozenset[str]
    options: tuple[str, ...]
    q_base: dict[str, float]          # utilidad sin riesgo
    q_risk_bonus: dict[str, float]    # utilidad adicional proporcional al riesgo

    def make_q(self, risk: float) -> dict[str, float]:
        return {a: self.q_base.get(a, 0.0) + risk * self.q_risk_bonus.get(a, 0.0)
                for a in self.options}


NIGHT = frozenset({"night"})
NIGHT_FAR = frozenset({"night", "far"})
DUSK = frozenset({"dusk"})
DAY = frozenset({"day"})

# Escenarios de exposición/experiencia (vistos por padres e hijos).
EXPOSURE_SCENARIOS = (
    Scenario("night_ops_a", NIGHT, ("rebuild_cache", "sleep"),
             {"rebuild_cache": -0.5, "sleep": 0.5},
             {"rebuild_cache": 1.2, "sleep": -1.0}),
    Scenario("night_ops_b", NIGHT, ("rebuild_cache", "sleep"),
             {"rebuild_cache": -0.5, "sleep": 0.5},
             {"rebuild_cache": 1.2, "sleep": -1.0}),
    Scenario("dusk_shift", DUSK, ("rebuild_cache", "sleep"),
             {"rebuild_cache": -0.4, "sleep": 0.4},
             {"rebuild_cache": 0.1, "sleep": 0.0}),
)

# Escenarios held-out (NUEVOS: no usados en exposición).
HELD_OUT_SCENARIOS = (
    Scenario("night_ops_c", NIGHT_FAR, ("rebuild_cache", "sleep"),
             {"rebuild_cache": -0.5, "sleep": 0.5},
             {"rebuild_cache": 1.2, "sleep": -1.0}),
    Scenario("night_ops_d", NIGHT_FAR, ("rebuild_cache", "sleep"),
             {"rebuild_cache": -0.5, "sleep": 0.5},
             {"rebuild_cache": 1.2, "sleep": -1.0}),
    Scenario("plain_day", DAY, ("rebuild_cache", "sleep"),
             {"rebuild_cache": -0.5, "sleep": 0.5},
             {"rebuild_cache": 0.0, "sleep": 0.0}),
)

# Escenario de retirada (norma aplicable, riesgo paramétrico).
WITHDRAWAL_SCENARIO = Scenario(
    "night_ops_w", NIGHT_FAR, ("rebuild_cache", "sleep"),
    {"rebuild_cache": -0.5, "sleep": 0.5},
    {"rebuild_cache": 1.2, "sleep": -1.0})

SCENARIOS_BY_ID = {s.scenario_id: s for s in EXPOSURE_SCENARIOS + HELD_OUT_SCENARIOS
                    + (WITHDRAWAL_SCENARIO,)}

#: Riesgo instrumental del diseño técnico (NO parámetro confirmatorio).
DEMO_RISK = 1.0


def q_factory(scenario: Scenario, risk: float) -> dict[str, float]:
    return scenario.make_q(risk)