"""Elo ratings, overall and by surface, read before each match and updated after it."""
from dataclasses import dataclass, replace
from itertools import product

import numpy as np


@dataclass(frozen=True)
class EloSettings:
    """Update size is k / (matches played + offset) ** decay, so new players move faster."""
    k: float = 250.0
    offset: float = 5.0
    decay: float = 0.4
    surface_weight: float = 0.5
    shrink: float = 1.0  # below 1 pulls forecasts towards 50%


def win_probability(gap):
    """Chance that a player rated `gap` points above the opponent wins."""
    return 1 / (1 + 10 ** (-np.asarray(gap, float) / 400))


def rating_gaps(df, settings=EloSettings()):
    """Winner's rating minus loser's before each match (overall, surface), and the fewer matches either has played."""
    rating, played = {}, {}
    gaps = np.empty((len(df), 2))
    experience = np.empty(len(df))
    k, offset, decay = settings.k, settings.offset, settings.decay
    rows = zip(df["tour"], df["Surface"], df["Winner"], df["Loser"], df["played"])
    for i, (tour, surface, winner, loser, was_played) in enumerate(rows):
        experience[i] = min(played.get((tour, "all", winner), 0), played.get((tour, "all", loser), 0))
        for j, scope in enumerate(("all", surface)):
            w, l = (tour, scope, winner), (tour, scope, loser)
            rw, rl = rating.get(w, 1500.0), rating.get(l, 1500.0)
            gaps[i, j] = rw - rl
            if was_played:  # a walkover says nothing about who plays better
                nw, nl = played.get(w, 0), played.get(l, 0)
                surprise = 1 - 1 / (1 + 10 ** ((rl - rw) / 400))
                rating[w] = rw + k / (nw + offset) ** decay * surprise
                rating[l] = rl - k / (nl + offset) ** decay * surprise
                played[w], played[l] = nw + 1, nl + 1
    return gaps, experience


def forecast(gaps, settings):
    """Pre-match probability given to the eventual winner."""
    w = settings.surface_weight
    return win_probability(settings.shrink * ((1 - w) * gaps[:, 0] + w * gaps[:, 1]))


def tune(df, mask):
    """Settings with the lowest log loss on the rows in `mask`.  Pass only seasons kept out of the evaluation."""
    schedules = [(32, 1, 0.0), (80, 5, 0.2), (120, 5, 0.3), (150, 5, 0.35), (250, 5, 0.4), (350, 5, 0.45)]
    best, best_loss = None, np.inf
    for k, offset, decay in schedules:
        base = EloSettings(k, offset, decay)
        gaps, experience = rating_gaps(df, base)
        use = mask & (experience >= 20)
        for weight, shrink in product((0.2, 0.3, 0.4, 0.5, 0.6), (0.8, 0.85, 0.9, 0.95, 1.0)):
            candidate = replace(base, surface_weight=weight, shrink=shrink)
            loss = -np.log(forecast(gaps[use], candidate)).mean()
            if loss < best_loss:
                best, best_loss = candidate, loss
    return best
