"""Uncertainty and forecast combination."""
import numpy as np


def logit(p):
    p = np.asarray(p, float)
    return np.log(p / (1 - p))


def cluster_ci(x, groups, n=2000, seed=0):
    """95% bootstrap interval for a mean, resampling whole groups because rows within one are related."""
    x = np.asarray(x, float)
    if len(x) == 0:
        return np.array([np.nan, np.nan])
    _, idx = np.unique(np.asarray(groups), return_inverse=True)
    totals, sizes = np.bincount(idx, weights=x), np.bincount(idx)
    draws = np.random.default_rng(seed).integers(0, len(totals), (n, len(totals)))
    return np.percentile(totals[draws].sum(axis=1) / sizes[draws].sum(axis=1), [2.5, 97.5])


def fit_weights(X, iters=25):
    """Logistic regression weights, with standard errors, when every row is written from the winner's side.

    Swapping the players flips the sign of each column, so there is no intercept and the label is always 1.
    """
    beta = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ beta))
        hessian = (X * (p * (1 - p))[:, None]).T @ X
        beta = beta + np.linalg.solve(hessian, X.T @ (1 - p))
    return beta, np.sqrt(np.diag(np.linalg.inv(hessian)))


def walk_forward(X, years, first):
    """Predict each season from `first` on, using weights fitted only to earlier seasons."""
    years = np.asarray(years)
    out = np.full(len(X), np.nan)
    for year in np.unique(years[years >= first]):
        beta, _ = fit_weights(X[years < year])
        test = years == year
        out[test] = 1 / (1 + np.exp(-X[test] @ beta))
    return out
