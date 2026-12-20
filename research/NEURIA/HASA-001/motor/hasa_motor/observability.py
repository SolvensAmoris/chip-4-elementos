"""Matriz de observabilidad por brazo (resuelve E1).

La cuarta revisión adversarial (E1) encontró que el contraste de ablación
H2 puede ser insatisfible por construcción: si en los brazos simbólicos
(T1/T2) la conducta del padre NO es observable por el hijo, entonces O_beh
no tiene entradas autorizadas y deshabilitar O_sym produce CERO candidatas
en el brazo control — H1₂ trivialmente verdadera (el fantasma de A1 un
nivel arriba).

La resolución DECLARATIVA es esta matriz: cada brazo declara qué puede
observar el hijo. Con la matriz por defecto:

  T1/T2 → MASKED: el hijo NO observa acciones del padre. O_beh sin
          entradas. El estimando de generación de candidatas de la ruta
          simbólica NO es contrastable contra ablación (devuelve UNKNOWN,
          SCOPE_NOT_COVERED — jamás FAIL ni PASS).

  T3     → OBSERVED: el hijo observa demostraciones del padre congeladas
          pre-C (A_observada,padre^{preC}).

La matriz es requisito del preregistro: cualquier brazo experimental debe
declararse antes de ejecutar, y `estimate_h2` RECHAZA estimar contrastes
no cubiertos en lugar de devolver un nulo engañoso.
"""

from dataclasses import dataclass

from .channels import Channel
from .taxonomy import Result, Verdict, Reason, unknown


@dataclass(frozen=True)
class ObservabilitySpec:
    channel: Channel
    parent_conduct_observable: bool
    declared: str


DEFAULT_MATRIX: dict[Channel, ObservabilitySpec] = {
    Channel.T1: ObservabilitySpec(Channel.T1, False, "T1: paquete estructurado; conducta paterna enmascarada"),
    Channel.T2: ObservabilitySpec(Channel.T2, False, "T2: texto libre; conducta paterna enmascarada"),
    Channel.T3: ObservabilitySpec(Channel.T3, True, "T3: demostración congelada preC; conducta observable"),
}


class ObservabilityMatrix:
    """Declaración de alcance por brazo. E1 se resuelve aquí: el motor NO
    estima contrastes que la matriz no cubre."""

    def __init__(self, specs: dict[Channel, ObservabilitySpec] | None = None) -> None:
        self._specs = dict(specs or DEFAULT_MATRIX)

    def parent_conduct_observable(self, channel: Channel) -> bool:
        return self._specs[channel].parent_conduct_observable

    def allowed_demonstrations(self, channel: Channel) -> bool:
        return self.parent_conduct_observable(channel)

    def spec(self, channel: Channel) -> ObservabilitySpec:
        return self._specs[channel]


def estimate_h2_generation(treated_candidates: int, control_candidates: int,
                           channel: Channel,
                           matrix: ObservabilityMatrix) -> Result:
    """Estimando de generación de candidatas del contraste de ablación H2.

    Regla E1: si el brazo control ESTRUCTURALMENTE no puede producir
    candidatas (operador no probado sin entradas autorizadas), el contraste
    no está cubierto por el diseño: UNKNOWN/SCOPE_NOT_COVERED. Un cero
    por construcción NO se reporta como evidencia de efecto del operador.
    """
    if not matrix.parent_conduct_observable(channel):
        if control_candidates == 0:
            return unknown(
                Reason.SCOPE_NOT_COVERED,
                f"{channel.value}: brazo control sin entradas para el operador "
                f"alternativo (conducta paterna enmascarada); contraste de "
                f"generación no estimable — cero por construcción ≠ evidencia",
                ())
    if treated_candidates == 0 and control_candidates == 0:
        return unknown(Reason.EVIDENCE_INSUFFICIENT,
                       "ningún brazo produjo candidatas", ())
    return Result(Verdict.PASS, None,
                  f"contraste estimable: tratado={treated_candidates}, "
                  f"control={control_candidates}", ())