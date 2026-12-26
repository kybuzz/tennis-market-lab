import json

import numpy as np
import pandas as pd
import pytest

from agents.lab import DISCOVERY, HOLDOUT, Lab, check_attack, check_spec
from agents.llm import Scripted, parse_json
from agents.run import report, run, seen
from tennis_lab.data import KEEP, clean

NAMES = [a + b for a in "abcdef" for b in "vwxyz"]  # letters only, because player keys drop everything else
GENEROUS = {"kind": "bet", "price": "best"}  # in the made-up data the best price pays 8% over fair


@pytest.fixture(scope="module")
def raw():
    """Made-up seasons 2004 to 2022: 30 players, fair Pinnacle prices plus a margin, and a generous best price."""
    rng = np.random.default_rng(1)
    skill = rng.normal(0, 1, 30)
    rows = []
    for day in pd.date_range("2004-01-05", "2022-12-20", freq="W-MON"):
        for _ in range(8):
            a, b = rng.choice(30, 2, replace=False)
            p = 1 / (1 + np.exp(skill[b] - skill[a]))
            w, l, pw = (a, b, p) if rng.random() < p else (b, a, 1 - p)
            rows.append({"tour": "ATP", "Date": day, "Tournament": f"Week {day:%U}", "Surface": "Hard",
                         "Round": "1st Round", "Winner": NAMES[w], "Loser": NAMES[l],
                         "Comment": "Completed", "PSW": 0.97 / pw, "PSL": 0.97 / (1 - pw),
                         "AvgW": 0.96 / pw, "AvgL": 0.96 / (1 - pw), "B365W": 0.95 / pw, "B365L": 0.95 / (1 - pw),
                         "MaxW": 1.08 / pw, "MaxL": 1.08 / (1 - pw)})
    return pd.DataFrame(rows).reindex(columns=KEEP)


@pytest.fixture(scope="module")
def lab(raw):
    return Lab(clean(raw))


def test_spec_gets_defaults_and_bad_specs_are_refused():
    assert check_spec({"kind": "bet", "price": "best"})["max_odds"] == 1000
    for bad in [{"kind": "stocks"}, {"kind": "bet", "price": "betfair"}, {"kind": "forecast", "k": 9000},
                {"kind": "bet", "stake": 5}, {"kind": "bet", "min_odds": "2"}, "bet on favourites"]:
        with pytest.raises(ValueError):
            check_spec(bad)
    with pytest.raises(ValueError):
        check_attack({"attack": "delete the losses"})


def test_generous_prices_pass_and_a_haircut_breaks_them(lab):
    assert lab.run(GENEROUS, HOLDOUT)["passes"]
    assert not lab.run({"kind": "bet", "price": "pinnacle"}, HOLDOUT)["passes"]
    assert not lab.run(GENEROUS, HOLDOUT, {"attack": "haircut", "percent": 10})["passes"]
    with pytest.raises(ValueError):
        lab.run({"kind": "forecast"}, HOLDOUT, {"attack": "haircut"})


def test_discovery_results_do_not_depend_on_held_out_seasons(raw, lab):
    early = Lab(clean(raw[raw.Date.dt.year <= DISCOVERY[1]]))
    for spec in (GENEROUS, {"kind": "forecast"}, {"kind": "blend"}, {"kind": "bet", "value": "elo"}):
        assert early.run(spec, DISCOVERY) == lab.run(spec, DISCOVERY)
    assert early.run(GENEROUS, HOLDOUT)["n"] == 0


def test_reply_json_is_found_inside_a_code_fence():
    assert parse_json('```json\n{"brief": "look at bets"}\n```') == {"brief": "look at bets"}


def scripted_team(verdict):
    proposals = {"ideas": [{"reason": "Best prices include stale quotes.", "spec": GENEROUS},
                           {"reason": "Elo might be sharper.", "spec": {"kind": "forecast"}},
                           {"reason": "It went up last year.", "spec": {"kind": "bet", "side": "underdog"}},
                           {"reason": "Bet on everything.", "spec": {"kind": "bet", "stake": 100}}]}
    decisions = {"decisions": [{"proposal": 1, "accept": True, "why": "A mechanism."},
                               {"proposal": 2, "accept": True, "why": "A mechanism."},
                               {"proposal": 3, "accept": False, "why": "A pattern, not a mechanism."},
                               {"proposal": 4, "accept": True, "why": "Fine."}]}
    attacks = {"attacks": [{"idea": "H1", "why": "Nobody gets the best price.",
                            "attack": {"attack": "haircut", "percent": 10}},
                           {"idea": "H1", "why": "Not real.", "attack": {"attack": "bribe the umpire"}},
                           {"idea": "H9", "why": "No such idea.", "attack": {"attack": "halves"}}]}
    return {
        "coordinator": Scripted([{"brief": "Try each kind."},
                                 {"conclusions": [{"claim": "Only the best price paid.", "ideas": ["H1", "H77"]}]}]),
        "researcher": Scripted([proposals]),
        "judge": Scripted([decisions, {"verdicts": [{"idea": "H1", "verdict": verdict, "why": "Looks fine."}]}]),
        "challenger": Scripted([attacks, {"attacks": [attacks["attacks"][1]]}]),  # asked again, still not valid
    }


def test_a_run_follows_the_rules(lab):
    team = scripted_team("holds")
    ledger, briefs, conclusions = run(lab, team, rounds=1, ideas=5)
    by_id = {idea["id"]: idea for idea in ledger}

    assert [idea["status"] for idea in ledger] == ["paper only", "failed discovery", "screened out", "invalid"]
    assert "discovery" not in by_id["H3"] and "discovery" not in by_id["H4"]   # never tested
    assert "holdout" not in by_id["H2"]                                       # failed before the held-out seasons
    assert [("result" in a, "error" in a) for a in by_id["H1"]["attacks"]] == [(True, False), (False, True)]
    assert "bribe the umpire" in team["challenger"].asked[1]["user"]           # told which attack was refused
    assert conclusions == [{"claim": "Only the best price paid.", "ideas": ["H1"]}]

    # Nothing from the held-out seasons reaches an agent while ideas are still being proposed.
    assert all("holdout" not in idea for idea in seen(ledger))
    held_out = json.dumps(by_id["H1"]["holdout"]["value"])
    for role in ("researcher", "coordinator"):
        assert held_out not in team[role].asked[0]["user"]
    assert held_out in team["challenger"].asked[0]["user"]

    text = report(ledger, briefs, conclusions, {role: "scripted" for role in team})
    assert "| H1 | 1 | bet: price=best |" in text and "4 ideas proposed, 2 tested, 1 passed" in text


def test_the_judge_can_uphold_an_idea_that_survives_its_attacks(lab):
    team = scripted_team("holds")
    team["challenger"] = Scripted([{"attacks": [{"idea": "H1", "why": "Retirements.",
                                                 "attack": {"attack": "completed_only"}}]}])
    assert run(lab, team, rounds=1)[0][0]["status"] == "holds"


def test_an_idea_nobody_managed_to_attack_cannot_hold(lab):
    team = scripted_team("holds")
    team["challenger"] = Scripted([{"attacks": []}])
    assert run(lab, team, rounds=1)[0][0]["status"] == "paper only"


def test_later_steps_can_be_repeated_from_saved_research(lab):
    first = run(lab, scripted_team("holds"), rounds=1)
    research = ([{**idea, "status": "passed discovery" if idea.get("discovery", {}).get("passes") else idea["status"]}
                 for idea in seen(first[0])], first[1])
    team = scripted_team("holds")
    again = run(lab, {**team, "researcher": Scripted([]), "coordinator": Scripted(team["coordinator"].replies[1:])},
                research=research)
    assert [idea.get("holdout") for idea in again[0]] == [idea.get("holdout") for idea in first[0]]
