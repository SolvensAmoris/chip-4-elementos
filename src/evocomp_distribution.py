"""Adaptive, mass-accounted finite-state propagation for EVOCOMP-001.

This is a numerical prototype for the haploid RC2 selected-locus chain.
It does not construct a dense (N+1)x(N+1) transition matrix and does not
renormalize retained probability mass after truncating binomial tails.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import numpy as np
from scipy.stats import binom

from src.evocomp_oracle import transition_probability


@dataclass(frozen=True)
class DistributionResult:
    probabilities: dict[int, float]
    lost_mass: float
    lost_mass_by_generation: tuple[float, ...]
    active_states_by_generation: tuple[int, ...]
    mass_accounting_error: float


def propagate_distribution(
    initial_count: int,
    population_size: int,
    selection: float,
    mutation: float,
    generations: int,
    row_tail_budget: float = 1e-12,
    *,
    initial_distribution: Mapping[int, float] | None = None,
) -> DistributionResult:
    """Propagate the selected-locus Wright-Fisher distribution.

    For each occupied parental count k, retain the central binomial quantile
    interval whose two omitted tails are bounded by row_tail_budget. Omitted
    probability is accumulated and never silently rescaled.

    The simple bound on total omitted mass is generations*row_tail_budget,
    since each conditional row omits at most row_tail_budget and the retained
    parent masses sum to at most one. The returned mass_accounting_error
    checks retained mass + cumulative omitted mass against initial mass.
    """
    if not isinstance(population_size, int) or population_size <= 0:
        raise ValueError("population_size must be a positive integer")
    if not isinstance(generations, int) or generations < 0:
        raise ValueError("generations must be a non-negative integer")
    if not 0.0 < row_tail_budget < 1.0:
        raise ValueError("row_tail_budget must be in (0, 1)")
    if initial_distribution is None:
        if not isinstance(initial_count, int) or not 0 <= initial_count <= population_size:
            raise ValueError("initial_count must be an integer in [0, population_size]")
        current = {initial_count: 1.0}
    else:
        current = {int(k): float(v) for k, v in initial_distribution.items()}
        if not current:
            raise ValueError("initial_distribution must not be empty")
        if any(k < 0 or k > population_size for k in current):
            raise ValueError("initial states must be in [0, population_size]")
        if any(not np.isfinite(v) or v < 0.0 for v in current.values()):
            raise ValueError("initial masses must be finite and non-negative")
        if not np.isclose(sum(current.values()), 1.0, rtol=0.0, atol=1e-12):
            raise ValueError("initial_distribution must sum to one")

    lost_total = 0.0
    lost_by_generation: list[float] = []
    active_by_generation: list[int] = []

    for _ in range(generations):
        following: dict[int, float] = {}
        generation_loss = 0.0
        tail_target = row_tail_budget / 2.0

        for parental_count, parental_mass in current.items():
            if parental_mass == 0.0:
                continue
            p = parental_count / population_size
            q = transition_probability(p, selection, mutation)

            lower = int(binom.ppf(tail_target, population_size, q))
            upper = int(binom.ppf(1.0 - tail_target, population_size, q))
            lower = max(0, lower)
            upper = min(population_size, upper)

            omitted = float(
                binom.cdf(lower - 1, population_size, q)
                + binom.sf(upper, population_size, q)
            )
            if omitted > row_tail_budget * (1.0 + 1e-8) + 1e-15:
                raise ArithmeticError(
                    "binomial quantile interval exceeded row_tail_budget"
                )

            counts = np.arange(lower, upper + 1, dtype=np.int64)
            masses = binom.pmf(counts, population_size, q)
            for count, probability in zip(counts, masses):
                contribution = parental_mass * float(probability)
                if contribution:
                    key = int(count)
                    following[key] = following.get(key, 0.0) + contribution

            generation_loss += parental_mass * omitted

        lost_total += generation_loss
        current = following
        lost_by_generation.append(generation_loss)
        active_by_generation.append(len(current))

    retained_mass = float(sum(current.values()))
    accounting_error = abs((retained_mass + lost_total) - 1.0)
    return DistributionResult(
        probabilities=current,
        lost_mass=lost_total,
        lost_mass_by_generation=tuple(lost_by_generation),
        active_states_by_generation=tuple(active_by_generation),
        mass_accounting_error=accounting_error,
    )
