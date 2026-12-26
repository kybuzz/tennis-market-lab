import os
import sys

import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture
def matches():
    """Build a small cleaned match table from (winner, loser) pairs, one match a day."""
    from tennis_lab.data import KEEP, clean

    def build(pairs, **columns):
        days = pd.date_range("2020-01-01", periods=len(pairs))
        rows = [{"tour": "ATP", "Date": day, "Tournament": "Test", "Surface": "Hard", "Winner": w, "Loser": l,
                 "Comment": "Completed"} for day, (w, l) in zip(days, pairs)]
        return clean(pd.DataFrame(rows).assign(**columns).reindex(columns=KEEP))
    return build
