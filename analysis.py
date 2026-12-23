"""Compare Elo with the betting market and simulate simple flat-stake rules.

Usage: python analysis.py <data_dir>
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from tennis_lab import add_elo, bootstrap_ci, devig, load_matches

START = 2010  # earlier seasons only warm up the ratings
MIN_GAMES = 20


def usable(df):
    """Completed matches with sane Pinnacle and average odds and two established players."""
    ps = 1 / df.PSW + 1 / df.PSL
    avg = 1 / df.AvgW + 1 / df.AvgL
    ok = ((df.year >= START) & (df.Comment.astype(str).str.strip() == "Completed")
          & ps.between(1.0, 1.15) & avg.between(1.0, 1.15) & (df.min_games >= MIN_GAMES))
    ok &= (df[["PSW", "PSL", "AvgW", "AvgL"]] > 1).all(axis=1)  # decimal odds must exceed 1
    ratio = df.PSW / df.AvgW
    ok &= ratio.between(0.6, 1.67) & (df.PSL / df.AvgL).between(0.6, 1.67)  # drop likely typos
    return df[ok].copy()


def forecast_scores(d):
    rows = []
    cols = {"Pinnacle closing odds": "p_pin", "Average closing odds": "p_avg", "Elo": "p_elo"}
    for name, c in cols.items():
        p = d[c]
        rows.append({"forecast": name, "accuracy": ((p > .5) + .5 * (p == .5)).mean(),
                     "log_loss": -np.log(p).mean(), "brier": ((1 - p) ** 2).mean()})
    return pd.DataFrame(rows).set_index("forecast")


def long_form(d):
    """One row per player per match, so every bet is chosen from pre-match information only."""
    def side(o, p, won):
        return pd.DataFrame({"year": d.year, "odds": d[o], "p_elo": p, "won": won})
    s = pd.concat([side("PSW", d.p_elo, 1), side("PSL", 1 - d.p_elo, 0)], ignore_index=True)
    other = pd.concat([d.PSL, d.PSW], ignore_index=True)
    s["fav"], s["dog"] = s.odds < other, s.odds > other
    s["edge"] = s.p_elo * s.odds - 1
    s["ret"] = s.won * s.odds - 1
    return s


def betting(s):
    rules = {"Every favourite": s.fav, "Every underdog": s.dog,
             "Elo sees 5%+ value": s.edge > .05, "Elo sees 20%+ value": s.edge > .20,
             "Favourites at 1.25 or shorter": s.odds <= 1.25, "Underdogs at 5.00 or longer": s.odds >= 5}
    rows = []
    for name, mask in rules.items():
        r = s.ret[mask]
        lo, hi = bootstrap_ci(r)
        rows.append({"rule": name, "bets": len(r), "return": r.mean(), "low": lo, "high": hi})
    return pd.DataFrame(rows).set_index("rule")


def calibration_plot(d, path):
    fig, ax = plt.subplots(figsize=(6, 5.2))
    ax.plot([0, 1], [0, 1], color="#999", lw=1, ls="--", label="Perfect calibration")
    for c, name, col in [("p_pin", "Pinnacle closing odds", "#1f5fa8"), ("p_elo", "Elo", "#d9662b")]:
        p = np.r_[d[c], 1 - d[c]]
        y = np.r_[np.ones(len(d)), np.zeros(len(d))]
        g = pd.DataFrame({"p": p, "y": y}).groupby(np.minimum((p * 20).astype(int), 19)).mean()
        ax.plot(g.p, g.y, marker="o", ms=4, color=col, label=name)
    ax.set(xlabel="Forecast win probability", ylabel="Share of matches won", xlim=(0, 1), ylim=(0, 1),
           title="Forecasts against results")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)


def main(root):
    d = usable(add_elo(load_matches(root)))
    d["p_pin"], d["p_avg"] = devig(d.PSW, d.PSL), devig(d.AvgW, d.AvgL)
    print(f"{len(d):,} matches, {d.Date.min():%b %Y} to {d.Date.max():%b %Y}")
    print(d.tour.value_counts().to_string(), "\n")
    print(forecast_scores(d).round(4).to_string(), "\n")
    bets = betting(long_form(d))
    print((bets.assign(**{c: 100 * bets[c] for c in ["return", "low", "high"]})).round(1).to_string(), "\n")
    print("Log loss of Pinnacle odds by margin-removal method")
    for m in ["proportional", "power", "shin"]:
        print(f"  {m:<13}{-np.log(devig(d.PSW, d.PSL, m)).mean():.5f}")
    calibration_plot(d, "calibration.png")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data")
