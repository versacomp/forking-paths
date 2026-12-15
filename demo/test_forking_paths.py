from math import sqrt
from statistics import NormalDist

import numpy as np
import pytest

from forking_paths import (
    deflated_sharpe,
    expected_max_sharpe,
    moments,
    probabilistic_sharpe,
    sharpe,
)


def test_sharpe_matches_definition():
    r = np.array([0.01, -0.02, 0.03, 0.0])
    assert sharpe(r) == pytest.approx(r.mean() / r.std(ddof=1))


def test_psr_is_half_at_benchmark():
    assert probabilistic_sharpe(0.05, 0.05, 1000, 0.0, 3.0) == pytest.approx(0.5)


def test_psr_normal_case():
    expected = NormalDist().cdf(0.1 * sqrt(1000) / sqrt(1 + 0.5 * 0.01))
    assert probabilistic_sharpe(0.1, 0.0, 1001, 0.0, 3.0) == pytest.approx(expected)


def test_expected_max_one_trial_is_zero():
    assert expected_max_sharpe(1, 0.01) == 0.0


def test_expected_max_grows_with_trials():
    vals = [expected_max_sharpe(n, 0.01) for n in (2, 10, 100, 1000)]
    assert all(a < b for a, b in zip(vals, vals[1:]))
    assert vals[2] == pytest.approx(0.1 * 2.5306, rel=1e-3)


def test_dsr_equals_psr_for_one_trial():
    r = np.random.default_rng(0).normal(0.0, 0.01, 1260)
    skew, kurt = moments(r)
    expected = probabilistic_sharpe(sharpe(r), 0.0, 1260, skew, kurt)
    assert deflated_sharpe(r, 1, 0.01) == pytest.approx(expected)
