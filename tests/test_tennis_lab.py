import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from analysis import usable
from tennis_lab import add_elo, devig, expected


@pytest.mark.parametrize("method", ["proportional", "power", "shin"])
def test_devig_sums_to_one(method):
    a, b = np.array([1.2, 1.9, 6.0]), np.array([4.5, 1.9, 1.12])
    assert np.allclose(devig(a, b, method) + devig(b, a, method), 1)


def test_devig_even_match_is_half():
    for method in ["proportional", "power", "shin"]:
        assert devig([1.9], [1.9], method)[0] == pytest.approx(0.5)


def test_expected_is_symmetric():
    assert expected(1600, 1500) + expected(1500, 1600) == pytest.approx(1)


def matches(pairs):
    return pd.DataFrame([{"tour": "ATP", "Surface": "Hard", "Winner": w, "Loser": l} for w, l in pairs])


def test_elo_uses_only_earlier_matches():
    short = add_elo(matches([("A", "B"), ("A", "B")]))
    longer = add_elo(matches([("A", "B"), ("A", "B"), ("B", "A")]))
    assert short.p_elo[0] == 0.5
    assert short.p_elo[1] > 0.5
    assert np.allclose(short.p_elo, longer.p_elo[:2])


def test_impossible_odds_are_dropped():
    row = {"year": 2020, "Comment": "Completed", "min_games": 50, "PSW": 1.05, "PSL": 13.0, "AvgW": 1.05, "AvgL": 12.0}
    df = pd.DataFrame([row, {**row, "PSW": 0.974, "PSL": 36.86, "AvgW": 1.01, "AvgL": 22.51}])
    assert list(usable(df).index) == [0]
