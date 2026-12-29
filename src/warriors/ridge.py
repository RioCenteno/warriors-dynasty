"""Step 6: ridge regression on every NBA lineup (regularised adjusted plus-minus).

Each stint gives two rows, one per team on offense:

    points per 100 possessions = average + home edge
                                 + offense effects of the five attackers
                                 + defense effects of the five defenders

weighted by possessions. Every player in the league gets an offense and a
defense effect, so opponents and teammates are both accounted for. The ridge
penalty pulls each effect toward 0 (an average player) unless the data
insists. Its size is picked by predicting games left out of the fit.

Read as a Bayesian model, the same penalty says player effects are normal
around 0, which gives a covariance matrix and so honest +/- ranges.
"""
import csv
import sys
from math import erf, sqrt

import duckdb
import numpy as np
from scipy import sparse
from scipy.linalg import cho_factor, cho_solve

from .config import CORE, DB, ROOT, SEASONS

WINDOWS = {
    "2014-16 before Durant": (2014, 2015),
    "2016-19 with Durant": (2016, 2017, 2018),
    "2021-22 title": (2021,),
    "2014-22 all eight seasons": tuple(SEASONS),
}
PENALTIES = [250, 500, 1000, 1500, 2000, 3000, 4000, 6000, 8000, 12000, 20000]
FOLDS = 10


def load(con, seasons, playoffs=None, garbage=True):
    """Stints with five known players a side and at least one possession."""
    where = "" if playoffs is None else f"AND playoffs = {playoffs}"
    df = con.sql(f"""SELECT * FROM (
            SELECT s.*, g.season, g.playoffs,
                   coalesce(sum(s.home_pts - s.away_pts) OVER (PARTITION BY s.game_id ORDER BY s.stint
                       ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING), 0) margin
            FROM stints s JOIN games g USING (game_id))
        WHERE season IN {tuple(seasons) + (0,)} {where}
          AND len(home_lineup) = 5 AND len(away_lineup) = 5 AND home_poss + away_poss > 0
        ORDER BY game_id, stint""").df()
    if not garbage:  # fourth quarter or later, one side up 15 or more
        df = df[~((df.period >= 4) & (df.margin.abs() >= 15))]
    return df.reset_index(drop=True)


def design(df, pairs=()):
    """Build the matrix. Columns: offense effects, defense effects, pair effects, home."""
    home, away = np.stack(df.home_lineup), np.stack(df.away_lineup)
    ids = np.unique(np.concatenate([home, away]))
    n, p = len(df), len(ids)
    h, a = np.searchsorted(ids, home), np.searchsorted(ids, away)
    off, dfn = np.vstack([h, a]), np.vstack([a, h])
    rows = np.repeat(np.arange(2 * n), 5)
    ones = np.ones(10 * n)
    blocks = [sparse.csr_matrix((ones, (rows, off.ravel())), (2 * n, p)),
              # Sign flipped so that a positive defense effect means fewer points allowed.
              sparse.csr_matrix((-ones, (rows, dfn.ravel())), (2 * n, p))]
    for x, y in pairs:
        i, j = np.searchsorted(ids, [x, y])
        both = lambda m: ((m == i).any(1) & (m == j).any(1)).astype(float)
        blocks += [sparse.csr_matrix(both(off)[:, None]), sparse.csr_matrix(-both(dfn)[:, None])]
    side = np.r_[np.ones(n), -np.ones(n)] / 2
    X = sparse.hstack([*blocks, side[:, None]]).tocsr()
    poss = np.r_[df.home_poss, df.away_poss].astype(float)
    pts = np.r_[df.home_pts, df.away_pts].astype(float)
    # Free throws can leave points in a stint that has no possession of its own.
    # Fold those into a weight of one possession rather than lose the points.
    w = np.where((poss == 0) & (pts > 0), 1.0, poss)
    keep = w > 0
    y = 100 * pts[keep] / w[keep]
    game = np.r_[df.game_id, df.game_id][keep]
    return X[keep], y, w[keep], game, ids


def grams(X, y, w):
    Xw = X.multiply(w[:, None]).tocsr()
    return (X.T @ Xw).toarray(), Xw.T @ y


def penalty_matrix(size, lam):
    d = np.full(size, float(lam))
    d[-1] = 1e-6  # home edge is not penalised
    return d


def solve(G, b, lam):
    A = G.copy()
    A[np.diag_indices_from(A)] += penalty_matrix(len(A), lam)
    c = cho_factor(A, lower=True, overwrite_a=True)
    return cho_solve(c, b), c


def cross_validate(X, y, w, game, seed=0):
    """Weighted squared error on held-out games, per penalty."""
    games = np.unique(game)
    fold = np.random.default_rng(seed).integers(0, FOLDS, len(games))[np.searchsorted(games, game)]
    parts = [grams(X[fold == k], y[fold == k], w[fold == k]) for k in range(FOLDS)]
    G, b = sum(g for g, _ in parts), sum(v for _, v in parts)
    err = np.zeros((len(PENALTIES), FOLDS))
    for k, (g, v) in enumerate(parts):
        t = fold == k
        for i, lam in enumerate(PENALTIES):
            beta, _ = solve(G - g, b - v, lam)
            err[i, k] = np.sum(w[t] * (y[t] - X[t] @ beta) ** 2)
    return err.sum(1) / w.sum()


class Fit:
    """A fitted window. `effect(player)` gives (offense, defense, net)."""

    def __init__(self, df, lam=None, pairs=(), seed=0):
        X, y, w, game, self.ids = design(df, pairs)
        self.mean = np.average(y, weights=w)
        y = y - self.mean
        self.X, self.y, self.w, self.game = X, y, w, game
        self.cv = None
        if lam is None:
            self.cv = cross_validate(X, y, w, game, seed)
            lam = PENALTIES[int(np.argmin(self.cv))]
        self.lam = lam
        G, b = grams(X, y, w)
        self.beta, self.chol = solve(G, b, lam)
        # Noise per possession. Ranges scale with it.
        self.sigma2 = np.sum(w * (y - X @ self.beta) ** 2) / len(y)

    def contrast(self, vec):
        """Estimate and standard deviation of any weighted sum of coefficients."""
        sd = np.sqrt(self.sigma2 * vec @ cho_solve(self.chol, vec))
        return float(vec @ self.beta), float(sd)

    def vector(self, weights, part="net"):
        v, p = np.zeros(len(self.beta)), len(self.ids)
        for pid, k in weights.items():
            i = np.searchsorted(self.ids, pid)
            if part in ("net", "offense"):
                v[i] += k
            if part in ("net", "defense"):
                v[p + i] += k
        return v

    def pair_vector(self, k, part="net"):
        v, start = np.zeros(len(self.beta)), 2 * len(self.ids) + 2 * k
        v[start] = part in ("net", "offense")
        v[start + 1] = part in ("net", "defense")
        return v


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    names = dict(con.sql("SELECT player_id, name FROM players").fetchall())
    folder = ROOT / "results"
    out, versus, cvs = [], [], []
    for label, seasons in WINDOWS.items():
        df = load(con, seasons)
        fit = Fit(df)
        poss = {}
        for side, n in (("home_lineup", df.home_poss + df.away_poss), ("away_lineup", df.home_poss + df.away_poss)):
            for five, k in zip(df[side], n):
                for pid in five:
                    poss[pid] = poss.get(pid, 0) + k
        p = len(fit.ids)
        total = fit.beta[:p] + fit.beta[p:2 * p]
        regular = np.array([poss[i] >= 1000 * len(seasons) for i in fit.ids])  # used for ranks only
        order = [i for i in np.argsort(-total) if regular[i]]
        rank = {fit.ids[i]: r for r, i in enumerate(order, 1)}
        print(f"\n{label}: {len(df):,} stints, {p} players, penalty {fit.lam}, "
              f"home edge {fit.beta[-1]:.1f}, {len(order)} regulars")
        cvs += [dict(window=label, penalty=q, error=round(e, 3)) for q, e in zip(PENALTIES, fit.cv)]
        on_gsw = {int(r[0]) for r in con.sql(f"""SELECT DISTINCT unnest(lineup) FROM team_stints
            WHERE team_id = 1610612744 AND season IN {tuple(seasons) + (0,)}""").fetchall()}
        for i in np.argsort(-total):
            pid = int(fit.ids[i])
            if not regular[i]:
                continue
            net, sd = fit.contrast(fit.vector({pid: 1}))
            out.append(dict(window=label, rank=rank[pid], of=len(order), player=names[pid],
                            warrior=int(pid in on_gsw), possessions=int(poss[pid]),
                            offense=round(float(fit.beta[i]), 1), defense=round(float(fit.beta[p + i]), 1),
                            net=round(net, 1), sd=round(sd, 1)))
        for r in out:
            if r["window"] == label and (r["rank"] <= 8 or r["player"] in CORE):
                print(f"  {r['rank']:4} {r['player']:26} off {r['offense']:5.1f} def {r['defense']:5.1f} "
                      f"net {r['net']:5.1f} ± {r['sd']:.1f}  ({r['possessions']:,})")
        core = [c for c in CORE if any(r["window"] == label and r["player"] == c for r in out)]
        for x in range(len(core)):
            for y in range(x + 1, len(core)):
                d, sd = fit.contrast(fit.vector({CORE[core[x]]: 1, CORE[core[y]]: -1}))
                chance = 0.5 * (1 + erf(d / sd / sqrt(2)))
                versus.append(dict(window=label, first=core[x], second=core[y], difference=round(d, 1),
                                   sd=round(sd, 1), chance_first_better=round(chance, 2)))
        sys.stdout.flush()
    for name, rows in (("ridge_players", out), ("ridge_head_to_head", versus), ("ridge_penalty", cvs)):
        with (folder / f"{name}.csv").open("w", newline="") as f:
            wr = csv.DictWriter(f, rows[0].keys())
            wr.writeheader()
            wr.writerows(rows)
    print()
    for v in versus:
        print(v)
    for c in cvs:
        print(c["window"], c["penalty"], c["error"])


if __name__ == "__main__":
    main()
