import numpy as np
import pandas as pd

from tennis_lab.data import player_key
from tennis_lab.elo import EloSettings, forecast, rating_gaps, win_probability


def p_elo(df):
    return forecast(rating_gaps(df)[0], EloSettings())


def test_spelling_variants_are_one_player():
    keys = player_key(pd.Series(["Del Potro J.M.", "Del Potro J. M.", "Carreno-Busta P.", "Carreno Busta P."]))
    assert keys[0] == keys[1] and keys[2] == keys[3] and keys[0] != keys[2]


def test_win_probability_is_symmetric():
    assert win_probability(100) + win_probability(-100) == 1


def test_forecasts_do_not_change_when_later_matches_are_added(matches):
    short = p_elo(matches([("A", "B"), ("A", "B")]))
    longer = p_elo(matches([("A", "B"), ("A", "B"), ("B", "A")]))
    assert short[0] == 0.5
    assert short[1] > 0.5
    assert np.allclose(short, longer[:2])


def test_walkovers_do_not_move_ratings(matches):
    df = matches([("A", "B"), ("A", "B")], Comment=["Walkover", "Completed"])
    gaps, experience = rating_gaps(df)
    assert gaps[1].tolist() == [0, 0]
    assert experience[1] == 0


def test_a_result_on_one_surface_does_not_move_another(matches):
    gaps, _ = rating_gaps(matches([("A", "B"), ("A", "B")], Surface=["Clay", "Grass"]))
    assert gaps[1, 0] > 0
    assert gaps[1, 1] == 0
