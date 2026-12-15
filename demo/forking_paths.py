"""Forking Paths: count the variants an author tried, then deflate the result.

Statistics follow:
  * Bailey & Lopez de Prado (2012), "The Sharpe Ratio Efficient Frontier"
    (Probabilistic Sharpe Ratio, PSR).
  * Bailey & Lopez de Prado (2014), "The Deflated Sharpe Ratio: Correcting for
    Selection Bias, Backtest Overfitting and Non-Normality" (DSR).

All Sharpe values here are per-period (daily), not annualized.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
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
    for var in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(var, None)  # an inherited repo location would redirect every command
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


PASS_THRESHOLD = 0.95
DAILY_VOL = 0.01


def generate_strategies(n_trials: int, seed: int, n_days: int = 1260) -> np.ndarray:
    """Pure-noise strategies: ``n_trials`` rows of N(0, 0.01) daily returns."""
    rng = np.random.default_rng(seed)
    return rng.normal(0.0, DAILY_VOL, size=(n_trials, n_days))


@dataclass(frozen=True)
class Receipt:
    trials_observed: int
    best_trial: int  # 1-based, matches trial_0001 numbering
    headline_sharpe: float  # annualized
    psr_self_reported: float  # N = 1
    dsr_observed: float
    passes_self_reported: bool
    passes_observed: bool


def run(n_trials: int, seed: int, n_days: int = 1260) -> Receipt:
    """Generate noise, record it as git history, then judge the best trial."""
    strategies = generate_strategies(n_trials, seed, n_days)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repo = Path(tmp) / "trials"
        write_trial_history(repo, strategies, seed)
        trials_observed = count_trials(repo)

    sharpes = np.array([sharpe(row) for row in strategies])
    best = int(np.argmax(sharpes))
    best_returns = strategies[best]
    sr_variance = float(np.var(sharpes, ddof=1)) if n_trials > 1 else 0.0

    skew, kurt = moments(best_returns)
    psr = probabilistic_sharpe(float(sharpes[best]), 0.0, n_days, skew, kurt)
    dsr = deflated_sharpe(best_returns, trials_observed, sr_variance)
    return Receipt(
        trials_observed=trials_observed,
        best_trial=best + 1,
        headline_sharpe=float(sharpes[best]) * math.sqrt(ANNUALIZATION),
        psr_self_reported=psr,
        dsr_observed=dsr,
        passes_self_reported=psr >= PASS_THRESHOLD,
        passes_observed=dsr >= PASS_THRESHOLD,
    )


def format_receipt(r: Receipt) -> str:
    """Render the validation receipt as plain ASCII."""
    rule = "=" * 64
    thin = "-" * 64
    verdict = (
        "distinguishable from luck"
        if r.passes_observed
        else "not distinguishable from luck"
    )
    shown = "PASS" if r.passes_self_reported else "FAIL"
    known = "PASS" if r.passes_observed else "FAIL"
    def row(label: str, value: str) -> str:
        return f"  {label:<27} {value}"

    lines = [
        rule,
        "  FORKING PATHS - validation receipt",
        rule,
        "",
        "  What the author shows",
        thin,
        row("Best strategy:", f"trial_{r.best_trial:04d}"),
        row("Headline Sharpe (annual):", f"{r.headline_sharpe:.2f}"),
        row("PSR, 1 trial reported:", f"{r.psr_self_reported:.3f}   [{shown}]"),
        "",
        "  What the platform knows",
        thin,
        row("Trials observed in history:", str(r.trials_observed)),
        row("Deflated Sharpe (DSR):", f"{r.dsr_observed:.3f}   [{known}]"),
        row("Verdict:", verdict),
        "",
        rule,
        "  Every strategy here is pure noise. Method: Bailey & Lopez de Prado",
        "  (PSR 2012, Deflated Sharpe Ratio 2014).",
        rule,
    ]
    return "\n".join(lines) + "\n"


def _min_int(minimum: int):
    def parse(text: str) -> int:
        try:
            value = int(text)
        except ValueError:
            raise argparse.ArgumentTypeError(f"invalid int value: {text!r}") from None
        if value < minimum:
            raise argparse.ArgumentTypeError(f"must be >= {minimum}")
        return value

    return parse


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="forking_paths",
        description="Show a pure-noise strategy collapse once its trial count is applied.",
    )
    parser.add_argument("--trials", type=_min_int(1), default=200, help="strategies tried (default 200)")
    parser.add_argument("--seed", type=_min_int(0), default=42, help="random seed (default 42)")
    parser.add_argument("--days", type=_min_int(3), default=1260, help="days per strategy (default 1260); very short samples can make noise look significant")
    args = parser.parse_args(argv)
    try:
        receipt = run(args.trials, args.seed, args.days)
    except GitUnavailable:
        print("error: git is required to run this demo", file=sys.stderr)
        return 1
    sys.stdout.write(format_receipt(receipt))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
