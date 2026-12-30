"""Matched comparisons should ignore who else is on court and which shooters are used."""
import numpy as np
import pandas as pd

from warriors.shots import matched


def frame(rows):
    d = pd.DataFrame(rows, columns=["player_id", "on_0", "on_1", "efg"])
    return d.assign(season=2015, playoffs=False, on_2=False, on_3=False)


def test_better_shooters_playing_with_the_star_is_not_credited_to_him():
    # Shooter 1 always makes 60%, shooter 2 always 40%. Star 1 mostly plays with shooter 1.
    rows = [(1, False, True, .6)] * 90 + [(1, False, False, .6)] * 10 + [(2, False, True, .4)] * 10 + [(2, False, False, .4)] * 90
    d = frame(rows)
    assert d[d.on_1].efg.mean() - d[~d.on_1].efg.mean() > 0.15
    assert abs(matched(d, 1, "efg")[0]) < 1e-12


def test_another_star_on_court_is_not_credited_to_him():
    # Star 0 adds 10 points. Star 1 adds nothing but usually plays alongside star 0.
    rows = [(1, True, True, .6)] * 80 + [(1, True, False, .6)] * 20 + [(1, False, True, .5)] * 20 + [(1, False, False, .5)] * 80
    d = frame(rows)
    assert abs(matched(d, 1, "efg")[0]) < 1e-12
    assert np.isclose(matched(d, 0, "efg")[0], 0.1)
