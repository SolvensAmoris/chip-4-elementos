"""Canales de transmisión tipados: L^pkg (T1/T2) y L^beh (T3) — M1.

§3 de v0.4: la variable de transmisión se tipa por canal. L^pkg es un
paquete simbólico; L^beh es una secuencia de acciones demostradas. El
contrato prohíbe mezclarlos.

T2 renderiza el mismo contenido objetivo a texto libre mediante un
renderizador interno VERSIONADO (TEXT/0.1). El parser interno
(PARSE/0.1) recupera los rasgos del texto. Ninguno de los dos es el
extractor externo de calibración (§4.1) — son render/parse del contrato
de canal, no instrumentos de medición (declaración D3).
"""

from dataclasses import dataclass
from enum import Enum

from .ledger import digest
from .narrative import Narrative, SCHEMA_FIELDS

RENDER_VERSION = "TEXT/0.1"
PARSE_VERSION = "PARSE/0.1"


class Channel(str, Enum):
    T1 = "T1_PKG"       # simbólico estructurado
    T2 = "T2_TEXT"      # simbólico en texto libre
    T3 = "T3_BEH"       # demostración conductual


def is_package_channel(channel: Channel) -> bool:
    return channel in (Channel.T1, Channel.T2)


def render_text(narrative: Narrative) -> str:
    """Render determinista del contenido objetivo a texto libre (T2)."""
    pres = narrative.prescription
    lines = [f"[Se cuenta que] actor {narrative.actor}",
             f"evento: {narrative.event}.",
             f"se dice que la causa fue {narrative.cause}",
             f"y la consecuencia, {narrative.consequence}.",
             f"El origen señalado: {narrative.origin}.",
             f"Se recomienda, cuando {narrative.scope}: "
             + (f"{pres[1].lower()} {pres[0]}." if pres else "nada específico.")]
    return " ".join(lines)


def parse_text(text: str) -> dict:
    """Parser interno determinista de T2 (PARSE/0.1). NO es el extractor
    externo de calibración. Recupera un subconjunto de rasgos."""
    payload: dict = {"schema_version": Narrative().schema_version}
    if "actor " in text:
        payload["actor"] = text.split("actor ", 1)[1].split(" ", 1)[0].strip()
    if "evento: " in text:
        payload["event"] = text.split("evento: ", 1)[1].split(".", 1)[0].strip()
    if "la causa fue " in text:
        payload["cause"] = text.split("la causa fue ", 1)[1].split(" y", 1)[0].strip()
    if "la consecuencia, " in text:
        payload["consequence"] = text.split("la consecuencia, ", 1)[1].split(".", 1)[0].strip()
    if "El origen señalado: " in text:
        payload["origin"] = text.split("El origen señalado: ", 1)[1].split(".", 1)[0].strip()
    if "Se recomienda, cuando " in text:
        seg = text.split("Se recomienda, cuando ", 1)[1]
        scope = seg.split(":", 1)[0].strip()
        payload["scope"] = scope
        tail = seg.split(":", 1)[1].strip().rstrip(".") if ":" in seg else ""
        # regla PARSE/0.1: "<status> <acción>" con status del vocabulario
        for st in ("expected", "permitted", "prohibited"):
            if tail.startswith(st):
                action = tail[len(st):].strip()
                payload["prescription"] = [action, st.upper()]
                break
    return payload


@dataclass(frozen=True)
class LPkg:
    """Paquete simbólico L^pkg: SOLO campos semánticos + versión."""
    payload: dict

    def digest(self) -> str:
        return digest({"kind": "L_pkg", "payload": self.payload})


@dataclass(frozen=True)
class LBeh:
    """Demostración L^beh: secuencia congelada de (escenario, acción)."""
    demonstrations: tuple[tuple[str, str], ...]  # (scenario_id, action)

    def digest(self) -> str:
        return digest({"kind": "L_beh",
                       "demonstrations": [list(d) for d in self.demonstrations]})