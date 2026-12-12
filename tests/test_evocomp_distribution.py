import numpy as np
import pytest
from scipy.stats import binom

from src.evocomp_distribution import propagate_distribution
from src.evocomp_oracle import transition_probability


def exact_distribution(initial_count, n, s, mu, generations):
    current = {initial_count: 1.0}
    for _ in range(generations):
        following = {}
        for k, mass in current.items():
            q = transition_probability(k / n, s, mu)
            for j in range(n + 1):
                probability = float(binom.pmf(j, n, q))
                if probability:
                    following[j] = following.get(j, 0.0) + mass * probability
        current = following
    return current


def test_zero_generations_preserves_initial_state():
    result = propagate_distribution(3, 20, 0.01, 1e-5, 0)
    assert result.probabilities == {3: 1.0}
    assert result.lost_mass == 0.0
    assert result.mass_accounting_error == pytest.approx(0.0)


def test_truncated_propagation_accounts_for_omitted_mass():
    result = propagate_distribution(
        3, 20, 0.01, 1e-5, 4, row_tail_budget=1e-8
    )
    assert result.lost_mass >= 0.0
    assert result.lost_mass <= 4e-8 + 1e-12
    assert result.mass_accounting_error < 1e-10
    assert len(result.active_states_by_generation) == 4


def test_tightening_tail_budget_does_not_increase_lost_mass():
    loose = propagate_distribution(5, 30, 0.02, 1e-4, 3, 1e-5)
    tight = propagate_distribution(5, 30, 0.02, 1e-4, 3, 1e-9)
    assert tight.lost_mass <= loose.lost_mass + 1e-14


def test_small_population_matches_exact_chain_with_error_bound():
    n, generations = 12, 3
    exact = exact_distribution(2, n, 0.03, 1e-4, generations)
    approx = propagate_distribution(
        2, n, 0.03, 1e-4, generations, row_tail_budget=1e-12
    )
    keys = set(exact) | set(approx.probabilities)
    l1 = sum(
        abs(exact.get(k, 0.0) - approx.probabilities.get(k, 0.0))
        for k in keys
    )
    # L1 distance is bounded by twice the explicitly omitted probability mass,
    # up to floating-point accumulation error.
    assert l1 <= 2 * approx.lost_mass + 1e-10
    assert approx.mass_accounting_error < 1e-10


def test_invalid_configuration_fails_closed():
    with pytest.raises(ValueError):
        propagate_distribution(3, 0, 0.01, 1e-5, 1)
    with pytest.raises(ValueError):
        propagate_distribution(3, 10, 0.01, 1e-5, -1)
    with pytest.raises(ValueError):
        propagate_distribution(3, 10, 0.01, 1e-5, 1, 0.0)
