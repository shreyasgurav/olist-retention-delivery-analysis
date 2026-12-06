import math

import pytest

from olist.stats import two_proportion_test


def test_equal_rates_give_no_difference():
    r = two_proportion_test(50, 1000, 50, 1000)
    assert r["diff"] == 0
    assert r["p_value"] == pytest.approx(1.0)
    assert not r["significant"]


def test_known_example_matches_hand_calculation():
    # 60/1000 vs 40/1000: pooled p = 0.05, se = sqrt(0.05*0.95*(2/1000)) = 0.009747
    r = two_proportion_test(60, 1000, 40, 1000)
    assert r["diff"] == pytest.approx(0.02)
    assert r["z"] == pytest.approx(0.02 / math.sqrt(0.05 * 0.95 * 0.002), rel=1e-6)
    assert r["p_value"] == pytest.approx(0.0400, abs=0.001)
    assert r["significant"]


def test_chi_square_agrees_with_z_test():
    r = two_proportion_test(59, 3669, 1048, 51560)
    assert r["chi2"] == pytest.approx(r["z"] ** 2, rel=1e-6)
    assert r["chi2_p_value"] == pytest.approx(r["p_value"], rel=1e-6)


def test_confidence_interval_contains_difference():
    r = two_proportion_test(30, 500, 45, 500)
    assert r["ci_low"] < r["diff"] < r["ci_high"]


def test_bad_input_raises():
    with pytest.raises(ValueError):
        two_proportion_test(5, 0, 1, 10)
    with pytest.raises(ValueError):
        two_proportion_test(11, 10, 1, 10)
