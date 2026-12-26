"""Compare Elo with the betting market, then look for a bet that makes money.

Usage: python analysis.py <data_dir>

Writes the tables to results/ and the two charts used in the README.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from tennis_lab.data import load_matches
from tennis_lab.elo import EloSettings, forecast, rating_gaps, tune
from tennis_lab.odds import devig
from tennis_lab.stats import cluster_ci, fit_weights, logit, walk_forward

START = 2010        # earlier seasons warm up the ratings and tune them, and are never scored
TUNE_FROM = 2005
FIRST_BLEND = 2013  # the combined forecast needs a few seasons to learn from
MIN_GAMES = 20
MAX_GAP = 1.67      # a price further than this from Pinnacle's is treated as a typo


def usable(df):
    """Matches from START on that were played, with sane odds and two established players."""
    ps, avg = 1 / df.PSW + 1 / df.PSL, 1 / df.AvgW + 1 / df.AvgL
    ok = ((df.year >= START) & df.played & (df.min_games >= MIN_GAMES)
          & ps.between(1.0, 1.15) & avg.between(1.0, 1.15))
    ok &= (df[["PSW", "PSL", "AvgW", "AvgL"]] > 1).all(axis=1)
    for side in "WL":
        ok &= (df["PS" + side] / df["Avg" + side]).between(1 / MAX_GAP, MAX_GAP)
    return df[ok].copy()


def add_forecasts(df, tuned):
    gaps, df["min_games"] = rating_gaps(df)
    df["p_elo"] = forecast(gaps, EloSettings())
    df["p_tuned"] = forecast(rating_gaps(df, tuned)[0], tuned)
    d = usable(df)
    d["p_pin"], d["p_avg"] = devig(d.PSW, d.PSL), devig(d.AvgW, d.AvgL)
    return d


def forecast_scores(d):
    names = {"Pinnacle closing odds": "p_pin", "Average closing odds": "p_avg",
             "Elo, tuned": "p_tuned", "Elo, standard settings": "p_elo"}
    rows = []
    for name, col in names.items():
        p = d[col]
        behind = np.log(d.p_pin) - np.log(p)
        lo, hi = cluster_ci(behind, d.event)
        rows.append({"forecast": name, "accuracy": ((p > .5) + .5 * (p == .5)).mean(),
                     "log_loss": -np.log(p).mean(), "brier": ((1 - p) ** 2).mean(),
                     "behind_pinnacle": behind.mean(), "low": lo, "high": hi})
    return pd.DataFrame(rows).set_index("forecast")


def blend_test(d):
    """Does Elo improve the market's forecast?  Each season is predicted from earlier seasons only."""
    market, both = logit(d[["p_pin"]]), logit(d[["p_pin", "p_tuned"]])
    beta, se = fit_weights(both)
    p_market, p_both = (walk_forward(X, d.year, FIRST_BLEND) for X in (market, both))
    test = (d.year >= FIRST_BLEND).to_numpy()
    gain = np.log(p_both[test]) - np.log(p_market[test])
    lo, hi = cluster_ci(gain, d.event[test])
    return pd.Series({"market_weight": beta[0], "market_se": se[0], "elo_weight": beta[1], "elo_se": se[1],
                      "matches": test.sum(), "log_loss_gain": gain.mean(), "low": lo, "high": hi})


def long_form(d):
    """One row per player per match, so every bet is chosen from pre-match information only."""
    def side(me, other, won):
        flip = (lambda p: p) if won else (lambda p: 1 - p)
        return pd.DataFrame({
            "year": d.year, "event": d.event, "status": d.status, "won": won,
            "tour": d.get("tour"), "surface": d.get("Surface"), "average": d.get("Avg" + me),
            "pinnacle": d["PS" + me], "opponent": d["PS" + other], "bet365": d["B365" + me], "best": d["Max" + me],
            "p_elo": flip(d.p_tuned), "p_pin": flip(d.p_pin)})
    return pd.concat([side("W", "L", 1), side("L", "W", 0)], ignore_index=True)


def betting(s):
    """Flat one-unit bets.  Bets on matches ended by retirement stand, and the player who advances wins."""
    elo_edge = s.p_elo * s.pinnacle - 1

    def beats_pinnacle(price, cap=MAX_GAP):
        return (price * s.p_pin > 1) & (price < cap * s.pinnacle)

    rules = [
        ("Every favourite", "pinnacle", s.pinnacle < s.opponent),
        ("Every underdog", "pinnacle", s.pinnacle > s.opponent),
        ("Favourites at 1.25 or shorter", "pinnacle", s.pinnacle <= 1.25),
        ("Underdogs at 5.00 or longer", "pinnacle", s.pinnacle >= 5),
        ("Elo sees 5%+ value", "pinnacle", elo_edge > .05),
        ("Elo sees 20%+ value", "pinnacle", elo_edge > .20),
        ("Bet365 beats Pinnacle's fair price", "bet365", beats_pinnacle(s.bet365)),
        ("Best price beats Pinnacle's fair price", "best", beats_pinnacle(s.best)),
        ("Same, ignoring prices 10%+ above Pinnacle", "best", beats_pinnacle(s.best, 1.10)),
    ]
    rows = []
    for name, price, mask in rules:
        b = s[mask]
        ret = b.won * b[price] - 1
        lo, hi = cluster_ci(ret, b.event)
        done = (b.status == "completed").to_numpy()
        seasons = ret.groupby(b.year).mean()
        rows.append({"rule": name, "price": price, "bets": len(b), "return": ret.mean(), "low": lo, "high": hi,
                     "completed_only": ret[done].mean(), "seasons_up": (seasons > 0).sum(), "seasons": len(seasons)})
    return pd.DataFrame(rows).set_index("rule")


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(length=0)


def calibration_plot(d, path):
    fig, ax = plt.subplots(figsize=(6, 5.2))
    ax.plot([0, 1], [0, 1], color="#999", lw=1, ls="--", label="Perfect calibration")
    for c, name, col in [("p_pin", "Pinnacle closing odds", "#1f5fa8"), ("p_elo", "Elo, standard settings", "#d9662b")]:
        p = np.r_[d[c], 1 - d[c]]
        y = np.r_[np.ones(len(d)), np.zeros(len(d))]
        g = pd.DataFrame({"p": p, "y": y}).groupby(np.minimum((p * 20).astype(int), 19)).mean()
        ax.plot(g.p, g.y, marker="o", ms=4, color=col, label=name)
    ax.set(xlabel="Forecast win probability", ylabel="Share of matches won", xlim=(0, 1), ylim=(0, 1),
           title="Forecasts against results")
    style(ax)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)


def returns_plot(bets, path):
    fig, ax = plt.subplots(figsize=(8, 4.4))
    y = np.arange(len(bets))[::-1]
    mid, lo, hi = (100 * bets[c].to_numpy() for c in ("return", "low", "high"))
    ax.axvline(0, color="#777", lw=1)
    ax.hlines(y, lo, hi, color="#1f5fa8", lw=2)
    ax.plot(mid, y, "o", ms=8, color="#1f5fa8", mec="white", mew=1.5)
    for yi, m in zip(y, mid):
        ax.text(1.01, yi, f"{m:+.1f}%", transform=ax.get_yaxis_transform(), va="center", fontsize=9, color="#333")
    ax.set_yticks(y, bets.index)
    ax.set(xlabel="Return per unit staked, % (line shows 95% interval)", xlim=(min(lo) - 1, max(hi) + 1))
    ax.set_title("What each betting rule would have returned", loc="left")
    ax.grid(axis="x", color="#eee")
    ax.set_axisbelow(True)
    style(ax)
    ax.spines["left"].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)


def main(root):
    df = load_matches(root)
    tuned = tune(df, (df.year.between(TUNE_FROM, START - 1) & (df.status == "completed")).to_numpy())
    d = add_forecasts(df, tuned)
    scores, blend, bets = forecast_scores(d), blend_test(d), betting(long_form(d))
    margin = pd.Series({m: -np.log(devig(d.PSW, d.PSL, m)).mean() for m in ("proportional", "power", "shin")},
                       name="log_loss").rename_axis("method")

    print(f"{len(d):,} matches, {d.Date.min():%b %Y} to {d.Date.max():%b %Y}: {d.tour.value_counts().to_dict()}")
    print(f"\nTuned on {TUNE_FROM}-{START - 1}: {tuned}")
    for title, table in [("Forecasts", scores), ("Elo and market combined", blend), ("Bets", bets),
                         ("Log loss by margin-removal method", margin)]:
        print(f"\n{title}\n{table.round(4).to_string()}")

    os.makedirs("results", exist_ok=True)
    for name, table in [("forecasts", scores), ("blend", blend.rename("value").rename_axis("quantity")),
                        ("bets", bets), ("margin_removal", margin)]:
        table.round(5).to_csv(f"results/{name}.csv")
    calibration_plot(d, "results/calibration.png")
    returns_plot(bets, "results/returns.png")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data")
