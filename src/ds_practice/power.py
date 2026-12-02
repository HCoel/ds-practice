import math

import numpy as np
from scipy import stats


def simulate_power(p_control, p_treat, n_per_arm, alpha=0.05, n_sims=5000, seed=0):
    """Share of simulated experiments where a two-proportion z-test rejects H0."""
    rng = np.random.default_rng(seed)
    # TODO 1: draw n_sims conversion COUNTS per arm in one go.
    #         Hint: rng.binomial(n, p, size) returns an array of length size.
    arm_one = rng.binomial(n_per_arm, p_control, n_sims)
    arm_two = rng.binomial(n_per_arm, p_treat, n_sims)
    # TODO 2: turn counts into rates p_c, p_t.
    p_c = arm_one / n_per_arm
    p_t = arm_two / n_per_arm
    # TODO 3: pooled rate = (x_c + x_t) / (2 * n). Standard error under H0:
    #         sqrt(pool * (1 - pool) * 2 / n)
    pooled_rate = (arm_one + arm_two) / (2 * n_per_arm)
    se = np.sqrt(pooled_rate * (1 - pooled_rate) * 2 / n_per_arm)
    # TODO 4: z = (p_t - p_c) / se; two-sided p = 2 * stats.norm.sf(abs(z)).
    #         Guard se == 0 (both arms 0% or 100%).
    # sf = survival function (1 - CDF); prob of seeing value more extreme than z
    # two sided test (pos or neg tail) therefore *2
    z = np.where(se == 0, 0, ((p_t - p_c) / se))
    two_sided_p = 2 * stats.norm.sf(abs(z))
    # TODO 5: return the fraction of p-values below alpha.
    return (two_sided_p < alpha).mean()


def find_n(
    p_control, p_treat, target=0.8, alpha=0.05, lo=100, hi=200_000, n_sims=5000, seed=0
):
    """Smallest n per arm with simulated power >= target (to within ~50)."""
    # TODO 8: binary search on n. While hi - lo > 50: test mid;
    #         if power >= target, move hi down, else move lo up.
    # TODO 9: pass the SAME seed every call (common random numbers).
    while hi - lo > 50:
        mid = (hi + lo) // 2
        power = simulate_power(p_control, p_treat, mid, alpha, n_sims, seed)
        if power >= target:
            hi = mid
        else:
            lo = mid
    # hi = smallest n where power >= target
    return hi


def find_mde(p_control, n_per_arm, target=0.8, alpha=0.05, n_sims=5000, seed=0):
    """Smallest absolute lift detectable with power >= target."""
    # TODO 10: same idea, but search over lift in [0, 0.5 - p_control]
    #          until the interval is < 0.0005.
    # n_per_arm and p_control -> fixed.
    # searching for smallest lift (increase in conversion rate),
    # you can reliably detect with 80% power

    # lift = p_treat - p_pcontrol
    # p_treat = p_control + lift
    lo = 0
    hi = 0.5 - p_control
    while hi - lo > 0.0005:
        mid = (hi + lo) / 2
        p_treat = p_control + mid
        power = simulate_power(p_control, p_treat, n_per_arm, alpha, n_sims, seed)
        if power >= target:
            hi = mid
        else:
            lo = mid
    return hi


def closed_form_n(p1, p2, alpha=0.05, power=0.8):
    # ppf = percent point function = inverse of CDF
    # CDF asks 'what prob corresponds to this z-score'
    # ppf asks the reverse -> what z-score corresponds to this prob?

    # norm.ppf(0.975) gives the z-score where 97.5% of the dist falls below it.

    # TODO 11: z_a = norm.ppf(1 - alpha/2), z_b = norm.ppf(power)
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    pbar = (p1 + p2) / 2
    n = (
        z_a * np.sqrt(2 * pbar * (1 - pbar))
        + z_b * np.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    ) ** 2 / (p2 - p1) ** 2
    return math.ceil(n)
