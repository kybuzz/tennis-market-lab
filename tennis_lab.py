"""Core functions: data loading, Elo ratings, margin removal and simple statistics."""
import glob
import os

import numpy as np
import pandas as pd

ODDS = ["B365W", "B365L", "PSW", "PSL", "AvgW", "AvgL"]
KEEP = ["tour", "Date", "Tournament", "Surface", "Round", "Winner", "Loser", "Comment"] + ODDS
ROUNDS = {"1st Round": 1, "2nd Round": 2, "3rd Round": 3, "4th Round": 4, "Round Robin": 4,
          "Quarterfinals": 5, "Semifinals": 6, "The Final": 7}


def load_matches(root):
    """Load ATP (2000-2025) and WTA (2007-2025) matches with closing odds, in playing order."""
    frames = []
    for tour, name in [("ATP", "MLT/df_atp.csv"), ("WTA", "MLT/df_wta.csv")]:
        d = pd.read_csv(os.path.join(root, name), low_memory=False)
        d["Date"] = pd.to_datetime(d["Date"])
        frames.append(d[d["Date"].dt.year <= 2019].assign(tour=tour))
    for path in sorted(glob.glob(os.path.join(root, "rss-wimbledon-2025/src/main_package/data/20*_*.csv"))):
        name = os.path.basename(path)
        if int(name[:4]) < 2020:
            continue  # already covered by the first source
        d = pd.read_csv(path, low_memory=False)
        d["Date"] = pd.to_datetime(d["Date"], format="mixed")
        frames.append(d.assign(tour="WTA" if "women" in name else "ATP"))
    df = pd.concat([f.reindex(columns=KEEP) for f in frames], ignore_index=True)
    df[ODDS] = df[ODDS].apply(pd.to_numeric, errors="coerce")
    df = df.dropna(subset=["Winner", "Loser", "Date"])
    for c in ["Winner", "Loser"]:
        df[c] = df[c].astype(str).str.strip()
    df = df.drop_duplicates(subset=["tour", "Date", "Tournament", "Winner", "Loser"])
    df["round_no"] = df["Round"].map(ROUNDS).fillna(0)
    df = df.sort_values(["Date", "round_no"], kind="mergesort").reset_index(drop=True)
    df["year"] = df["Date"].dt.year
    return df


def expected(ra, rb):
    """Elo win probability of a player rated ra against one rated rb."""
    return 1 / (1 + 10 ** ((np.asarray(rb) - np.asarray(ra)) / 400))


def add_elo(df):
    """Add pre-match win probability of the eventual winner: half overall Elo, half surface Elo.

    Ratings are stored before each match is used to update them, so there is no look-ahead.
    """
    rating, games = {}, {}

    def step(n):
        return 250.0 / (n + 5) ** 0.4  # large updates for new players, smaller with experience

    surface = df["Surface"].replace({"Carpet": "Hard"}).fillna("Hard")
    probs = np.empty(len(df))
    seen = np.empty(len(df))
    for i, (tour, surf, w, l) in enumerate(zip(df["tour"], surface, df["Winner"], df["Loser"])):
        p = []
        seen[i] = min(games.get((tour, "all", w), 0), games.get((tour, "all", l), 0))
        for scope in ("all", surf):
            kw, kl = (tour, scope, w), (tour, scope, l)
            rw, rl = rating.get(kw, 1500.0), rating.get(kl, 1500.0)
            nw, nl = games.get(kw, 0), games.get(kl, 0)
            e = 1 / (1 + 10 ** ((rl - rw) / 400))
            rating[kw], rating[kl] = rw + step(nw) * (1 - e), rl - step(nl) * (1 - e)
            games[kw], games[kl] = nw + 1, nl + 1
            p.append(e)
        probs[i] = sum(p) / 2
    return df.assign(p_elo=probs, min_games=seen)


def _bisect(f, lo, hi, iters=80):
    """Vectorised bisection for f increasing in x."""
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


def bootstrap_ci(x, n=2000, seed=0):
    """95% bootstrap interval for a mean."""
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    means = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(n)]
    return np.percentile(means, [2.5, 97.5])
