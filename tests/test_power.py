import pytest
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

from ds_practice.power import closed_form_n, find_mde, find_n, simulate_power


def statsmodels_n(p1, p2):
    h = proportion_effectsize(p2, p1)  # Cohen's h (arcsine)
    return NormalIndPower().solve_power(effect_size=h, alpha=0.05, power=0.8)


def test_aa_false_positive_rate():
    assert simulate_power(0.10, 0.10, 3000, n_sims=20000) == pytest.approx(
        0.05, abs=0.01
    )


def test_power_increases_with_n():
    ns = [1000, 3000, 8000]
    powers = [simulate_power(0.10, 0.12, n, n_sims=2000) for n in ns]
    assert all(lo < hi for lo, hi in zip(powers, powers[1:], strict=False))


def test_sample_size_matches_statsmodels():
    expected = statsmodels_n(0.10, 0.12)
    assert find_n(0.10, 0.12) == pytest.approx(expected, rel=0.05)


def test_closed_form_matches_statsmodels():
    expected = statsmodels_n(0.10, 0.12)
    assert closed_form_n(0.10, 0.12) == pytest.approx(expected, rel=0.01)


def test_mde_roundtrip():
    assert find_mde(0.10, 3841) == pytest.approx(0.02, abs=0.002)
