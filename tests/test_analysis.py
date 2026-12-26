import pandas as pd
import pytest

from analysis import betting, long_form, usable

GOOD = {"year": 2020, "played": True, "min_games": 50, "PSW": 1.05, "PSL": 13.0, "AvgW": 1.05, "AvgL": 12.0}


@pytest.mark.parametrize("change", [
    {"PSW": 0.974, "PSL": 36.86},   # decimal odds cannot be below 1
    {"PSW": 2.5, "PSL": 1.62},      # far from the market average, so a typo
    {"min_games": 3},
    {"played": False},
    {"year": 2009},
])
def test_unusable_rows_are_dropped(change):
    assert list(usable(pd.DataFrame([GOOD, {**GOOD, **change}])).index) == [0]


def test_returns_are_worked_out_from_the_price_taken():
    match = {"year": 2020, "event": "Test", "status": "completed", "PSW": 1.8, "PSL": 2.1, "B365W": 1.7, "B365L": 2.2,
             "MaxW": 2.0, "MaxL": 2.2, "p_tuned": 0.5, "p_pin": 0.54}
    bets = betting(long_form(pd.DataFrame([match])))
    assert bets.loc["Every favourite", "return"] == pytest.approx(0.8)   # the winner, at Pinnacle's 1.80
    assert bets.loc["Every underdog", "return"] == -1
    best = bets.loc["Best price beats Pinnacle's fair price"]            # 2.00 x 0.54 > 1, 2.20 x 0.46 > 1
    assert best["bets"] == 2
    assert best["return"] == pytest.approx(0.0)                          # wins 1.00, loses 1.00
