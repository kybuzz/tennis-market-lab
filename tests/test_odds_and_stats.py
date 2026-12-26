import numpy as np
import pytest

from tennis_lab.odds import devig
from tennis_lab.stats import cluster_ci, fit_weights, walk_forward

METHODS = ["proportional", "power", "shin"]


def simulate(n, weights, seed=0):
    """Two forecasts, written from the winner's side, where the truth is a known mix of the two."""
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 2))
    p = 1 / (1 + np.exp(-X @ np.array(weights)))
    won = rng.random(n) < p
    return np.where(won[:, None], X, -X)


@pytest.mark.parametrize("method", METHODS)
def test_devig_sums_to_one(method):
    a, b = np.array([1.2, 1.9, 6.0]), np.array([4.5, 1.9, 1.12])
    assert np.allclose(devig(a, b, method) + devig(b, a, method), 1)


@pytest.mark.parametrize("method", METHODS)
def test_devig_even_match_is_half(method):
    assert devig([1.9], [1.9], method)[0] == pytest.approx(0.5)


def test_fit_weights_recovers_the_truth():
    beta, se = fit_weights(simulate(40_000, [1.0, 0.0]))
    assert np.all(np.abs(beta - [1.0, 0.0]) < 4 * se)


def test_walk_forward_ignores_the_season_it_predicts():
    X = simulate(3_000, [1.0, 0.5])
    years = np.repeat([2018, 2019, 2020], 1_000)
    before = walk_forward(X, years, 2019)
    changed = X.copy()
    changed[years == 2020] *= -1
    after = walk_forward(changed, years, 2019)
    assert np.isnan(before[years == 2018]).all()
    assert np.allclose(before[years == 2019], after[years == 2019])
    assert np.allclose(before[years == 2020], 1 - after[years == 2020])


def test_cluster_interval_is_wider_when_rows_repeat():
    x = np.random.default_rng(0).normal(size=200)
    repeated, groups = np.repeat(x, 10), np.repeat(np.arange(200), 10)
    lo, hi = cluster_ci(repeated, groups)
    naive_lo, naive_hi = cluster_ci(repeated, np.arange(2_000))
    assert hi - lo > 2 * (naive_hi - naive_lo)
