import numpy as np
import pytest

from ds_practice.peeking import false_alarm_rate, peek_points, two_proportion_z

ALPHA = 0.05


# --- peek_points ---------------------------------------------------------


def test_peek_points_evenly_spaced_and_end_at_n():
    np.testing.assert_array_equal(peek_points(1000, 4), [250, 500, 750, 1000])


def test_single_peek_is_at_the_end():
    np.testing.assert_array_equal(peek_points(1000, 1), [1000])


def test_peek_points_strictly_increasing_when_uneven():
    points = peek_points(7, 3)
    assert points[-1] == 7
    assert np.all(np.diff(points) > 0)


@pytest.mark.parametrize("n_peeks", [0, -1, 11])
def test_peek_points_rejects_bad_n_peeks(n_peeks):
    with pytest.raises(ValueError):
        peek_points(10, n_peeks)


# --- two_proportion_z ----------------------------------------------------


def test_z_matches_hand_calculation():
    # 100 vs 120 conversions out of 1000 each: pooled p = 0.11
    expected = (0.12 - 0.10) / np.sqrt(0.11 * 0.89 * (2 / 1000))
    z = two_proportion_z(np.array([100]), np.array([120]), np.array([1000]))
    assert z[0] == pytest.approx(expected)


def test_z_is_zero_when_no_one_converts():
    z = two_proportion_z(np.array([0]), np.array([0]), np.array([50]))
    assert z[0] == 0.0


# --- false_alarm_rate ----------------------------------------------------


def test_one_peek_is_close_to_alpha():
    n_sims = 20_000
    rate = false_alarm_rate(2000, 0.1, n_peeks=1, n_sims=n_sims, alpha=ALPHA)
    # Allow 4 standard errors of simulation noise.
    tolerance = 4 * np.sqrt(ALPHA * (1 - ALPHA) / n_sims)
    assert abs(rate - ALPHA) < tolerance


def test_peeking_inflates_false_alarms():
    once = false_alarm_rate(2000, 0.1, n_peeks=1, n_sims=5000, alpha=ALPHA)
    often = false_alarm_rate(2000, 0.1, n_peeks=20, n_sims=5000, alpha=ALPHA)
    assert often > 2 * once


def test_same_seed_gives_same_answer():
    a = false_alarm_rate(500, 0.1, n_peeks=5, n_sims=1000, seed=7)
    b = false_alarm_rate(500, 0.1, n_peeks=5, n_sims=1000, seed=7)
    assert a == b


def test_zero_base_rate_never_alarms():
    assert false_alarm_rate(500, 0.0, n_peeks=10, n_sims=500) == 0.0


def test_peeks_reuse_the_same_users():
    # Nested peeks (cumsum) give ~19% at 10 peeks; fresh data at every
    # peek gives ~39%. 0.29 sits halfway, far outside simulation noise.
    rate = false_alarm_rate(5000, 0.1, n_peeks=10, n_sims=5000, alpha=ALPHA)
    assert rate < 0.29


@pytest.mark.parametrize(
    "kwargs",
    [
        {"base_rate": -0.1},
        {"base_rate": 1.5},
        {"alpha": 0.0},
        {"alpha": 1.0},
        {"n_sims": 0},
    ],
)
def test_rejects_bad_inputs(kwargs):
    args = {"n_per_arm": 100, "base_rate": 0.1, "n_peeks": 5} | kwargs
    with pytest.raises(ValueError):
        false_alarm_rate(**args)
