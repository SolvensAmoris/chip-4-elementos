"""Wright-Fisher one-generation transition helpers for EVOCOMP-001.

The RC2 oracle is haploid, with selection, symmetric mutation, then sampling.
Directional-mutation and diploid-genotype helpers are explicitly separate
extensions; they do not redefine the RC2 base model.
"""
from __future__ import annotations

import numpy as np


def selected_frequency_after_selection(p: float, s: float) -> float:
    """Haploid RC2: allele-1 frequency after selection (w1=1+s, w0=1)."""
    _validate_probability(p, "p")
    _validate_selection(s)
    return p * (1.0 + s) / (1.0 + s * p)


def frequency_after_symmetric_mutation(p_selected: float, mu: float) -> float:
    """Allele-1 probability after symmetric 0<->1 mutation."""
    _validate_probability(p_selected, "p_selected")
    _validate_probability(mu, "mu")
    return mu + (1.0 - 2.0 * mu) * p_selected


def frequency_after_directional_mutation(
    p_selected: float, mu_A_to_a: float, mu_a_to_A: float
) -> float:
    """Allele-A probability after directional mutation A->a and a->A."""
    _validate_probability(p_selected, "p_selected")
    _validate_probability(mu_A_to_a, "mu_A_to_a")
    _validate_probability(mu_a_to_A, "mu_a_to_A")
    return (1.0 - mu_A_to_a) * p_selected + mu_a_to_A * (1.0 - p_selected)


def transition_probability(p: float, s: float, mu: float) -> float:
    """RC2 haploid conditional probability q of allele 1 in a new offspring."""
    p_sel = selected_frequency_after_selection(p, s)
    return frequency_after_symmetric_mutation(p_sel, mu)


def diploid_additive_frequency_after_selection(p: float, s: float) -> float:
    """Diploid alternative under HWE and w_aa=1, w_Aa=1+s/2, w_AA=1+s.

    This is not the haploid RC2 selection equation. It returns the allele-A
    frequency in the gamete pool after viability selection.
    """
    _validate_probability(p, "p")
    _validate_selection(s)
    w_aa = 1.0
    w_Aa = 1.0 + s / 2.0
    w_AA = 1.0 + s
    f_aa = (1.0 - p) ** 2
    f_Aa = 2.0 * p * (1.0 - p)
    f_AA = p**2
    mean_fitness = f_aa * w_aa + f_Aa * w_Aa + f_AA * w_AA
    allele_A_contribution = f_AA * w_AA + 0.5 * f_Aa * w_Aa
    return allele_A_contribution / mean_fitness


def sample_next_count(
    p: float, s: float, mu: float, population_size: int, rng: np.random.Generator
) -> int:
    """Draw K~Binomial(N,q) for one haploid RC2 Wright-Fisher generation."""
    if not isinstance(population_size, int) or population_size <= 0:
        raise ValueError("population_size must be a positive integer")
    q = transition_probability(p, s, mu)
    return int(rng.binomial(population_size, q))


def _validate_selection(s: float) -> None:
    if s <= -1.0:
        raise ValueError("s must be greater than -1")


def _validate_probability(value: float, name: str) -> None:
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be in [0, 1]")
