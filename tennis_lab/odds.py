"""Turn bookmaker odds into fair probabilities."""
import numpy as np


def _bisect(f, lo, hi, iters=60):
    """Vectorised root finding for f increasing in x."""
    lo = np.asarray(lo, float).copy()
    hi = np.full_like(lo, hi)
    for _ in range(iters):
        mid = (lo + hi) / 2
        up = f(mid) > 0
        hi, lo = np.where(up, mid, hi), np.where(up, lo, mid)
    return (lo + hi) / 2


def devig(o1, o2, method="power"):
    """Fair probability of side 1 from two-way decimal odds, with the bookmaker margin removed.

    Methods: proportional, power, shin.  Assumes the odds contain a margin (1/o1 + 1/o2 >= 1).
    """
    q1, q2 = 1 / np.asarray(o1, float), 1 / np.asarray(o2, float)
    total = q1 + q2
    if method == "proportional":
        return q1 / total
    if method == "power":
        k = _bisect(lambda k: 1 - (q1 ** k + q2 ** k), np.full_like(q1, 0.5), 5.0)
        return q1 ** k
    if method == "shin":
        def p(z, q):
            return (np.sqrt(z ** 2 + 4 * (1 - z) * q ** 2 / total) - z) / (2 * (1 - z))
        z = _bisect(lambda z: 1 - (p(z, q1) + p(z, q2)), np.zeros_like(q1), 0.4)
        return p(z, q1)
    raise ValueError(f"unknown method: {method}")
