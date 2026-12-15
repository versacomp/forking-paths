"""Forking Paths: count the variants an author tried, then deflate the result.

Statistics follow:
  * Bailey & Lopez de Prado (2012), "The Sharpe Ratio Efficient Frontier"
    (Probabilistic Sharpe Ratio, PSR).
  * Bailey & Lopez de Prado (2014), "The Deflated Sharpe Ratio: Correcting for
    Selection Bias, Backtest Overfitting and Non-Normality" (DSR).

All Sharpe values here are per-period (daily), not annualized.
"""

from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np

ANNUALIZATION = 252
EULER_GAMMA = 0.5772156649

_NORM = NormalDist()


def sharpe(returns: np.ndarray) -> float:
    """Per-period Sharpe ratio: mean / sample std (ddof=1)."""
    r = np.asarray(returns, dtype=float)
    return float(r.mean() / r.std(ddof=1))


def moments(returns: np.ndarray) -> tuple[float, float]:
    """Return (skew, raw kurtosis; normal = 3) using population moments."""
    r = np.asarray(returns, dtype=float)
    d = r - r.mean()
    m2 = float(np.mean(d**2))
    skew = float(np.mean(d**3)) / m2**1.5
    kurt = float(np.mean(d**4)) / m2**2
    return skew, kurt


def probabilistic_sharpe(
    sr: float, sr_benchmark: float, n_obs: int, skew: float, kurtosis: float
) -> float:
    """PSR: probability the true Sharpe exceeds ``sr_benchmark``. Kurtosis is raw."""
    if n_obs < 3:
        raise ValueError("n_obs must be >= 3")
    denom = 1.0 - skew * sr + (kurtosis - 1.0) / 4.0 * sr**2
    if denom <= 0.0:
        raise ValueError("non-positive Sharpe variance term; inputs inconsistent")
    z = (sr - sr_benchmark) * math.sqrt(n_obs - 1) / math.sqrt(denom)
    return _NORM.cdf(z)


def expected_max_sharpe(n_trials: int, sr_variance: float) -> float:
    """Expected maximum Sharpe among ``n_trials`` independent zero-skill trials."""
    if n_trials < 1:
        raise ValueError("n_trials must be >= 1")
    if n_trials == 1:
        return 0.0
    g = EULER_GAMMA
    return math.sqrt(sr_variance) * (
        (1.0 - g) * _NORM.inv_cdf(1.0 - 1.0 / n_trials)
        + g * _NORM.inv_cdf(1.0 - 1.0 / (n_trials * math.e))
    )


def deflated_sharpe(returns: np.ndarray, n_trials: int, sr_variance: float) -> float:
    """DSR: PSR against the expected-max Sharpe of ``n_trials`` trials."""
    r = np.asarray(returns, dtype=float)
    if n_trials < 1:
        raise ValueError("n_trials must be >= 1")
    if r.size < 3:
        raise ValueError("need at least 3 observations")
    skew, kurt = moments(r)
    return probabilistic_sharpe(
        sharpe(r), expected_max_sharpe(n_trials, sr_variance), r.size, skew, kurt
    )
