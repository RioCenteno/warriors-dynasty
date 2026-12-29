"""The regression should recover effects it was given, and separate teammates."""
import numpy as np
import pandas as pd

from warriors.ridge import Fit


def league(effects, n=6000, seed=0):
    rng = np.random.default_rng(seed)
    ids = np.arange(len(effects))
    rows = []
    for i in range(n):
        ten = rng.permutation(ids)[:10]
        h, a = np.sort(ten[:5]), np.sort(ten[5:])
        edge = effects[h].sum() - effects[a].sum()
        rows.append((i // 20, h, a, 20, 20, (110 + edge / 2) / 5, (110 - edge / 2) / 5))
    return pd.DataFrame(rows, columns="game_id home_lineup away_lineup home_poss away_poss home_pts away_pts".split())


def test_recovers_known_effects():
    truth = np.random.default_rng(1).normal(0, 4, 30)
    fit = Fit(league(truth), lam=1)
    est = np.array([fit.contrast(fit.vector({i: 1}))[0] for i in range(30)])
    assert np.corrcoef(truth, est)[0, 1] > 0.99


def test_bigger_penalty_pulls_toward_average():
    df = league(np.random.default_rng(1).normal(0, 4, 30))
    size = lambda lam: np.abs(Fit(df, lam=lam).beta[:-1]).sum()
    assert size(100_000) < size(1_000) < size(1)
