"""Forking Paths: count the variants an author tried, then deflate the result.

Statistics follow:
  * Bailey & Lopez de Prado (2012), "The Sharpe Ratio Efficient Frontier"
    (Probabilistic Sharpe Ratio, PSR).
  * Bailey & Lopez de Prado (2014), "The Deflated Sharpe Ratio: Correcting for
    Selection Bias, Backtest Overfitting and Non-Normality" (DSR).

All Sharpe values here are per-period (daily), not annualized.
"""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
from pathlib import Path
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


BRANCH = "refs/heads/main"
_BASE_TIME = 1_700_000_000


class GitUnavailable(RuntimeError):
    """Raised when the ``git`` executable cannot be found on PATH."""


def _run_git(repo: Path, *args: str, stdin: bytes | None = None) -> str:
    """Run git in ``repo`` isolated from user/system config; return stdout."""
    exe = shutil.which("git")
    if exe is None:
        raise GitUnavailable("git was not found on PATH")
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    try:
        done = subprocess.run(
            [exe, "-c", "commit.gpgsign=false", *args],
            cwd=repo,
            input=stdin,
            capture_output=True,
            env=env,
            check=True,
        )
    except FileNotFoundError as exc:
        raise GitUnavailable("git was not found on PATH") from exc
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(f"git {args[0]} failed: {detail}") from exc
    return done.stdout.decode("utf-8")


def _data(payload: str) -> bytes:
    raw = payload.encode("utf-8")
    return b"data %d\n" % len(raw) + raw + b"\n"


def write_trial_history(repo: Path, strategies: np.ndarray, seed: int) -> None:
    """Write one commit per strategy row to ``refs/heads/main`` of ``repo``.

    A single ``git fast-import`` builds the whole history, so process-launch
    cost stays constant. Timestamps are fixed, making the history reproducible.
    """
    repo = Path(repo)
    repo.mkdir(parents=True, exist_ok=True)
    _run_git(repo, "init", "--quiet")
    stream = bytearray()
    for i, row in enumerate(np.asarray(strategies, dtype=float), start=1):
        sr = sharpe(row) * math.sqrt(ANNUALIZATION)
        record = json.dumps(
            {"trial": i, "seed": seed, "in_sample_sharpe_annualized": sr},
            sort_keys=True,
        )
        message = f"trial {i:04d}: in-sample Sharpe {sr:.2f}"
        stream += f"commit {BRANCH}\n".encode()
        stream += f"committer forking-paths <demo@example.invalid> {_BASE_TIME + i} +0000\n".encode()
        stream += _data(message)
        stream += f"M 100644 inline trials/trial_{i:04d}.json\n".encode()
        stream += _data(record + "\n")
    _run_git(repo, "fast-import", "--quiet", stdin=bytes(stream))


def count_trials(repo: Path) -> int:
    """Number of trials recorded: commits reachable from ``refs/heads/main``."""
    return int(_run_git(Path(repo), "rev-list", "--count", BRANCH).strip())
