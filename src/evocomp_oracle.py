"""Minimal Wright–Fisher haploid selected-locus transition oracle.

This module implements the conditional one-generation transition specified
in EVOCOMP-001 RC2: selection, symmetric mutation, then Wright–Fisher sampling.
It is not a full-genome or long-horizon simulator.
"""
from __future__ import annotations

import numpy as np


def selected_frequency_after_selection(p: float, s: float) -> float:
    """Allele-1 frequency after viability/parental selection."""
    _validate_probability(p, "p")
    if s <= -1.0:
        raise ValueError("s must be greater than -1")
    return p * (1.0 + s) / (1.0 + s * p)


def frequency_after_symmetric_mutation(p_selected: float, mu: float) -> float:
    """Allele-1 probability after symmetric 0<->1 mutation."""
    _validate_probability(p_selected, "p_selected")
    _validate_probability(mu, "mu")
    return mu + (1.0 - 2.0 * mu) * p_selected


def transition_probability(p: float, s: float, mu: float) -> float:
    """Conditional probability q of allele 1 in a new offspring."""
    p_sel = selected_frequency_after_selection(p, s)
    return frequency_after_symmetric_mutation(p_sel, mu)


def sample_next_count(
    p: float, s: float, mu: float, population_size: int, rng: np.random.Generator
) -> int:
    """Draw K~Binomial(N,q) for one Wright-Fisher generation."""
    if not isinstance(population_size, int) or population_size <= 0:
        raise ValueError("population_size must be a positive integer")
    q = transition_probability(p, s, mu)
    return int(rng.binomial(population_size, q))


def _validate_probability(value: float, name: str) -> None:
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be in [0, 1]")
