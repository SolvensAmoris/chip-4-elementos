"""Common Random Numbers (CRN) indexado por evento.

Requisito §8.1 de v0.4 (streams aleatorios compartidos): cada réplica
W/sham se ejecuta como par con la misma semilla y los mismos streams
exógenos, INDEXADOS POR EVENTO/AGENTE/GENERACIÓN para evitar desalineación
por consumo condicional.

Implementación: el valor de un stream es una función pura de
(semilla, clave). No hay estado de consumo: el orden en que se consultan
las claves no altera ningún valor (independencia de orden).

REGLA CRÍTICA (contraste pareado): la clave NO incluye el brazo, el
tratamiento ni la condición. Brazos emparejados consultan las mismas
claves y obtienen valores idénticos; la única divergencia autorizada es
la intervención declarada (W sobre Q) y sus consecuencias endógenas.
"""

import hashlib

MASK = 2**64


class CRN:
    """Common Random Numbers indexado. Sin estado mutable: determinista."""

    def __init__(self, seed: str) -> None:
        self.seed = seed

    def _draw(self, key: str) -> int:
        material = f"{self.seed}|{key}".encode("utf-8")
        return int.from_bytes(hashlib.sha256(material).digest()[:8], "big")

    def unit(self, namespace: str, *parts: object) -> float:
        """Valor en [0, 1). Clave canónica: namespace|partes, en orden dado."""
        key = "|".join([namespace, *(str(p) for p in parts)])
        return self._draw(key) / MASK

    def pick(self, namespace: str, n: int, *parts: object) -> int:
        """Índice uniforme en [0, n). n == 0 devuelve 0 (debe validarse fuera)."""
        if n <= 1:
            return 0
        key = "|".join([namespace, *(str(p) for p in parts)])
        return self._draw(key) % n

    def choose(self, namespace: str, options: tuple, *parts: object):
        """Selección uniforme determinista de una tupla (inmutable)."""
        return options[self.pick(namespace, len(options), *parts)]