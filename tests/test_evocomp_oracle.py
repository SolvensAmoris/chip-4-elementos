import math

import numpy as np
import pytest

from src.evocomp_oracle import (
    diploid_additive_frequency_after_selection,
    frequency_after_directional_mutation,
    frequency_after_symmetric_mutation,
    sample_next_count,
    selected_frequency_after_selection,
    transition_probability,
)


def test_selection_identity_without_selection():
    assert selected_frequency_after_selection(0.37, 0.0) == pytest.approx(0.37)


def test_selection_formula():
    p, s = 0.01, 0.01
    expected = p * (1 + s) / (1 + s * p)
    assert selected_frequency_after_selection(p, s) == pytest.approx(expected)


def test_symmetric_mutation_boundaries():
    assert frequency_after_symmetric_mutation(0.0, 1e-5) == pytest.approx(1e-5)
    assert frequency_after_symmetric_mutation(1.0, 1e-5) == pytest.approx(1 - 1e-5)


def test_transition_matches_rc2_equation():
    p, s, mu = 0.01, 0.01, 1e-5
    p_sel = p * (1 + s) / (1 + s * p)
    assert transition_probability(p, s, mu) == pytest.approx(
        mu + (1 - 2 * mu) * p_sel
    )


def test_invalid_inputs_fail_closed():
    with pytest.raises(ValueError):
        transition_probability(-0.1, 0.01, 1e-5)
    with pytest.raises(ValueError):
        transition_probability(0.1, 0.01, 1.1)
    with pytest.raises(ValueError):
        sample_next_count(0.1, 0.01, 1e-5, 0, np.random.default_rng(1))


def test_conditional_binomial_mean_and_variance():
    # Regression test for one-step transition mechanics, not SAP acceptance.
    n, reps = 10_000, 100_000
    p, s, mu = 0.01, 0.01, 1e-5
    q = transition_probability(p, s, mu)
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(20261211)))
    draws = rng.binomial(n, q, size=reps)
    observed_mean = float(draws.mean())
    observed_var = float(draws.var(ddof=1))
    expected_mean = n * q
    expected_var = n * q * (1 - q)
    mean_se = math.sqrt(expected_var / reps)
    variance_relative_se = math.sqrt(2 / (reps - 1))
    assert abs(observed_mean - expected_mean) <= 5 * mean_se
    assert abs(observed_var / expected_var - 1.0) <= 5 * variance_relative_se


def test_d7_symmetric_haploid_numeric_case():
    p_sel = selected_frequency_after_selection(0.3, 0.2)
    q_A = frequency_after_symmetric_mutation(p_sel, 0.01)
    assert p_sel == pytest.approx(18 / 53)
    assert q_A == pytest.approx(1817 / 5300)
    assert 10 * q_A == pytest.approx(3.4283018867924526)
    assert 10 * q_A * (1 - q_A) == pytest.approx(2.2529765040939838)


def test_d7_directional_haploid_numeric_case():
    p_sel = selected_frequency_after_selection(0.3, 0.2)
    q_A = frequency_after_directional_mutation(p_sel, 0.02, 0.005)
    assert p_sel == pytest.approx(18 / 53)
    assert q_A == pytest.approx(3563 / 10600)
    assert 10 * q_A == pytest.approx(3.361320754716981)
    assert 10 * q_A * (1 - q_A) == pytest.approx(2.2314730331078674)


def test_d7_diploid_additive_numeric_case():
    p_sel = diploid_additive_frequency_after_selection(0.3, 0.2)
    q_A = frequency_after_directional_mutation(p_sel, 0.02, 0.005)
    assert p_sel == pytest.approx(0.319811320754717)
    assert q_A == pytest.approx(0.31681603773584904)
    assert 20 * q_A == pytest.approx(6.336320754716981)
    assert 20 * q_A * (1 - q_A) == pytest.approx(4.3288727193841225)
