"""Step 9: where do a star's points come from, and where do they leak?

Same matched idea as shots.py, for whole possessions: compare the Warriors with
and without a star inside groups that share a season, stage and on/off status of
the other three stars. Uses the identity

    points = 2 x eFG% x shots + free throws made

so the gap in points per 100 possessions splits exactly into accuracy, number
of shots, and free throws, on offense and on defense. Real counts only.
Writes results/ledger.csv.
"""
import csv

import duckdb
import numpy as np
import pandas as pd

from .config import CORE, DB, GSW, ROOT
from .shots import WINDOWS

DRAWS = 1000
COUNTS = ["poss", "fga", "fgpts", "ft", "tov"]


def load(con):
    flags = ", ".join(f"list_contains(t.lineup, {pid}) AS on_{i}" for i, pid in enumerate(CORE.values()))
    side = lambda name, test: f"""
        sum(CASE WHEN {test} AND e.type IN (1, 2) THEN 1 ELSE 0 END) AS {name}_fga,
        sum(CASE WHEN {test} AND e.type = 1 THEN e.pts ELSE 0 END) AS {name}_fgpts,
        sum(CASE WHEN {test} AND e.type = 3 THEN e.pts ELSE 0 END) AS {name}_ft,
        sum(CASE WHEN {test} AND e.type = 5 AND e.action <> 0 THEN 1 ELSE 0 END) AS {name}_tov"""
    return con.sql(f"""
        WITH c AS (SELECT e.game_id, e.stint, {side('own', f'e.team_id = {GSW}')}, {side('opp', f'e.team_id <> {GSW}')}
                   FROM events e GROUP BY ALL)
        SELECT t.game_id, t.season, t.playoffs, {flags}, sum(t.poss) AS own_poss, sum(t.opp_poss) AS opp_poss,
               sum(t.pts) AS pts, sum(t.opp_pts) AS opp_pts,
               {', '.join(f'sum({a}_{b}) AS {a}_{b}' for a in ('own', 'opp') for b in COUNTS[1:])}
        FROM team_stints t JOIN c USING (game_id, stint) WHERE t.team_id = {GSW} GROUP BY ALL""").df()


def rates(t, side):
    """Totals -> points per 100, eFG%, shots per 100, free throws per 100, turnovers per 100."""
    poss, fga, fgpts, ft, tov = (t[..., k] for k in range(5))
    return np.stack([100 * (fgpts + ft) / poss, fgpts / 2 / fga, 100 * fga / poss, 100 * ft / poss, 100 * tov / poss])


def split_gap(d, star, w):
    others = [f"on_{i}" for i in range(4) if i != star]
    key = d.groupby(["season", "playoffs", *others], sort=False).ngroup().to_numpy()
    on = d[f"on_{star}"].to_numpy(bool)
    out, size = {}, key.max() + 1
    for side in ("own", "opp"):
        cols = d[[f"{side}_{c}" for c in COUNTS]].to_numpy(float) * w[:, None]
        t1 = np.stack([np.bincount(key, c * on, size) for c in cols.T], -1)
        t0 = np.stack([np.bincount(key, c * ~on, size) for c in cols.T], -1)
        ok = (t1[:, 0] > 0) & (t0[:, 0] > 0) & (t1[:, 1] > 0) & (t0[:, 1] > 0)
        t1, t0 = t1[ok], t0[ok]
        k = t1[:, 0] * t0[:, 0] / (t1[:, 0] + t0[:, 0])
        a, b = rates(t1, side), rates(t0, side)
        mean = lambda x: np.sum(k * x) / k.sum()
        accuracy = 2 * (a[1] - b[1]) * (a[2] + b[2]) / 2   # change in eFG% at average shot volume
        volume = 2 * (a[2] - b[2]) * (a[1] + b[1]) / 2     # change in shot volume at average eFG%
        out[side] = [mean(a[0] - b[0]), mean(accuracy), mean(volume), mean(a[3] - b[3]), mean(a[4] - b[4])]
    o, x = out["own"], out["opp"]
    return np.array([o[0] - x[0], o[0], o[1], o[2], o[3], o[4], -x[0], -x[1], -x[2], -x[3], x[4]])


NAMES = ["net", "offense", "off_accuracy", "off_shot_volume", "off_free_throws", "turnovers_per_100",
         "defense", "def_accuracy", "def_shot_volume", "def_free_throws", "forced_turnovers_per_100"]


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    data = load(con)
    counted = data.own_fgpts.sum() + data.own_ft.sum()
    print(f"points in ledger {counted:,.0f}, points in stints {data.pts.sum():,.0f}")
    rows = []
    for label, seasons in WINDOWS.items():
        era = data[data.season.isin(seasons)].reset_index(drop=True)
        for i, star in enumerate(CORE):
            if i == 3 and label != "2016-19 with Durant":
                continue
            rng = np.random.default_rng(0)
            est = split_gap(era, i, np.ones(len(era)))
            codes, games = pd.factorize(era.game_id)
            draws = np.stack([split_gap(era, i, rng.multinomial(len(games), np.full(len(games), 1 / len(games)))[codes])
                              for _ in range(DRAWS)])
            se = draws.std(0)
            row = dict(window=label, star=star)
            for n, e, s in zip(NAMES, est, se):
                row[n], row[f"{n}_se"] = round(e, 1), round(s, 1)
            rows.append(row)
    with (ROOT / "results" / "ledger.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"\n{r['window']} | {r['star']}")
        for n in NAMES:
            print(f"   {n:26}{r[n]:7.1f} ± {r[n + '_se']:.1f}")


if __name__ == "__main__":
    main()
