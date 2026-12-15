import json
import subprocess
from math import sqrt
from statistics import NormalDist

import numpy as np
import pytest

from forking_paths import (
    GitUnavailable,
    count_trials,
    deflated_sharpe,
    expected_max_sharpe,
    moments,
    probabilistic_sharpe,
    sharpe,
    write_trial_history,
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


def _strategies(n=25, days=60, seed=7):
    return np.random.default_rng(seed).normal(0.0, 0.01, size=(n, days))


def _git(repo, *args):
    return subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, text=True, check=True
    ).stdout


def test_count_matches_strategies(tmp_path):
    write_trial_history(tmp_path, _strategies(25), seed=7)
    assert count_trials(tmp_path) == 25


def test_each_commit_adds_one_trial_file(tmp_path):
    write_trial_history(tmp_path, _strategies(25), seed=7)
    names = _git(tmp_path, "ls-tree", "-r", "--name-only", "refs/heads/main").split()
    assert names == [f"trials/trial_{i:04d}.json" for i in range(1, 26)]
    data = json.loads(_git(tmp_path, "show", "refs/heads/main:trials/trial_0003.json"))
    assert {"trial", "seed", "in_sample_sharpe_annualized"} <= data.keys()
    assert data["trial"] == 3 and data["seed"] == 7


def test_history_is_deterministic(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    for d in (a, b):
        write_trial_history(d, _strategies(10), seed=7)
    assert _git(a, "rev-parse", "refs/heads/main") == _git(b, "rev-parse", "refs/heads/main")


def test_ignores_user_git_config(tmp_path, monkeypatch):
    cfg = tmp_path / "gitconfig"
    cfg.write_text("[init]\n\tdefaultBranch = trunk\n[commit]\n\tgpgsign = true\n")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(cfg))
    repo = tmp_path / "repo"
    write_trial_history(repo, _strategies(5), seed=7)
    assert count_trials(repo) == 5


def test_missing_git_raises(tmp_path, monkeypatch):
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))
    with pytest.raises(GitUnavailable):
        write_trial_history(tmp_path / "repo", _strategies(3), seed=7)
    with pytest.raises(GitUnavailable):
        count_trials(tmp_path / "repo")
