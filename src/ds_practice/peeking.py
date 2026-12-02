"""Simulate the "peeking problem" in A/B testing.

If you check an experiment's p-value several times while data is still
arriving, and stop as soon as it looks significant, you raise the chance of a
false alarm well above alpha. This module measures that inflation with A/A
tests: both arms share the same true conversion rate, so every "significant"
result is a false alarm.
"""

import numpy as np
from scipy import stats


def peek_points(n_per_arm: int, n_peeks: int) -> np.ndarray:
    """Return the user counts (per arm) at which we look at the results.

    Peeks are evenly spaced and the last one is always at ``n_per_arm``.
    For example, ``peek_points(1000, 4)`` gives ``[250, 500, 750, 1000]``.
    """
    if n_peeks < 1:
        raise ValueError(f"n_peeks must be at least 1, got {n_peeks}")
    if n_peeks > n_per_arm:
        raise ValueError(f"n_peeks ({n_peeks}) cannot exceed n_per_arm ({n_per_arm})")
    points = np.linspace(n_per_arm / n_peeks, n_per_arm, n_peeks)
    return np.round(points).astype(int)


def two_proportion_z(
    conversions_a: np.ndarray,
    conversions_b: np.ndarray,
    n: np.ndarray,
) -> np.ndarray:
    """Pooled two-proportion z statistic, element by element.

    ``n`` is the number of users in each arm (both arms are the same size).
    Where both arms have no conversions (or all conversions) the standard
    error is zero; we return z = 0 there, meaning "no evidence of a difference".
    """
    p_a = conversions_a / n
    p_b = conversions_b / n
    p_pool = (conversions_a + conversions_b) / (2 * n)
    se = np.sqrt(p_pool * (1 - p_pool) * (2 / n))
    return np.divide(p_b - p_a, se, out=np.zeros_like(se), where=se > 0)


def false_alarm_rate(
    n_per_arm: int,
    base_rate: float,
    n_peeks: int,
    n_sims: int = 10_000,
    alpha: float = 0.05,
    seed: int | None = 42,
) -> float:
    """Share of simulated A/A tests that are significant at ANY peek.

    Args:
        n_per_arm: Users per arm by the end of the experiment.
        base_rate: True conversion rate, identical in both arms.
        n_peeks: Number of evenly spaced looks at the data (1 = look once,
            at the end, which is the correct way).
        n_sims: Number of simulated experiments.
        alpha: Two-sided significance level used at every peek.
        seed: Random seed, so the same inputs give the same answer.

    Returns:
        A number between 0 and 1. With ``n_peeks=1`` it should be close
        to ``alpha``; with more peeks it grows.
    """
    if not 0 <= base_rate <= 1:
        raise ValueError(f"base_rate must be between 0 and 1, got {base_rate}")
    if not 0 < alpha < 1:
        raise ValueError(f"alpha must be between 0 and 1, got {alpha}")
    if n_sims < 1:
        raise ValueError(f"n_sims must be at least 1, got {n_sims}")

    rng = np.random.default_rng(seed)
    points = peek_points(n_per_arm, n_peeks)

    # Users who arrive between one peek and the next. Instead of simulating
    # every user, draw how many of each batch converted (a binomial draw),
    # then add the batches up. This gives exactly the same distribution as
    # simulating users one by one, but uses n_peeks numbers per experiment
    # instead of n_per_arm.
    batch_sizes = np.diff(points, prepend=0)
    shape = (n_sims, n_peeks)
    conversions_a = rng.binomial(batch_sizes, base_rate, size=shape).cumsum(axis=1)
    conversions_b = rng.binomial(batch_sizes, base_rate, size=shape).cumsum(axis=1)

    z = two_proportion_z(conversions_a, conversions_b, points)
    critical_z = stats.norm.ppf(1 - alpha / 2)
    significant_at_any_peek = (np.abs(z) > critical_z).any(axis=1)
    return float(significant_at_any_peek.mean())
