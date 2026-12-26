"""Load match results and odds from the two public sources into one table."""
import glob
import os

import pandas as pd

PRICES = ["B365W", "B365L", "PSW", "PSL", "AvgW", "AvgL", "MaxW", "MaxL"]
KEEP = ["tour", "Date", "Tournament", "Surface", "Round", "Winner", "Loser", "Comment"] + PRICES
ROUNDS = {"1st Round": 1, "2nd Round": 2, "3rd Round": 3, "4th Round": 4, "Round Robin": 4,
          "Quarterfinals": 5, "Semifinals": 6, "The Final": 7}
SURFACES = {"Carpet": "Hard", "Greenset": "Hard"}  # both too rare to rate separately
NOT_PLAYED = {"walkover", "walkoer", "awarded", "sched", "cancelled"}  # "walkoer" is in the source


def player_key(names):
    """Collapse spelling variants, such as "Del Potro J. M." and "Del Potro J.M.", to one key."""
    return names.astype(str).str.lower().str.replace(r"[^a-z]", "", regex=True)


def load_matches(root):
    """ATP (2000-2025) and WTA (2006-2025) matches with odds, in playing order."""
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
    return clean(pd.concat([f.reindex(columns=KEEP) for f in frames], ignore_index=True))


def clean(df):
    """Fix types and names, drop duplicates, and sort so that every row comes after what it depends on."""
    df = df.dropna(subset=["Winner", "Loser", "Date"]).copy()
    df[PRICES] = df[PRICES].apply(pd.to_numeric, errors="coerce")
    df["Winner"], df["Loser"] = player_key(df["Winner"]), player_key(df["Loser"])
    df["Surface"] = df["Surface"].replace(SURFACES).fillna("Hard")
    df["status"] = df["Comment"].astype(str).str.strip().str.lower()
    df["played"] = ~df["status"].isin(NOT_PLAYED)
    df = df.drop_duplicates(subset=["tour", "Date", "Tournament", "Winner", "Loser"])
    df["round_no"] = df["Round"].map(ROUNDS).fillna(0)
    df = df.sort_values(["Date", "round_no"], kind="mergesort").reset_index(drop=True)
    df["year"] = df["Date"].dt.year
    df["event"] = df["tour"] + " " + df["Tournament"].astype(str) + " " + df["year"].astype(str)
    return df
