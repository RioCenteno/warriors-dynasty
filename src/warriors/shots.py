"""Step 8: did teammates get better shots, or make more, with a star on court?

Every number here is a count of real shots. No simulation and no regression.

For each star and each teammate's shot we ask whether the star was on court.
A plain with/without split mostly measures who else was out there, so shots are
compared only inside matched groups: same shooter, same season, same stage
(regular or playoffs), same on/off status of the other three stars. The
differences are averaged across groups, giving most weight to groups with
plenty of shots on both sides.

Measures, all as effective field goal % (a three counts 1.5 times a two):
  efg      what actually went in
  quality  what the rest of the league makes from the same spots that season
  making   efg minus quality: accuracy beyond where the shot came from
Writes results/shots_*.csv.
"""
import csv

import duckdb
import numpy as np
import pandas as pd

from .combos import ERAS
from .config import CORE, DB, GSW, REFERENCE, ROOT, season_label

DRAWS = 300
HEAVE = 40  # feet; desperation shots are left out of the comparisons
WINDOWS = {**ERAS, "all three": tuple(sorted({s for e in ERAS.values() for s in e}))}


def load(con):
    flags = ", ".join(f"list_contains(t.lineup, {pid}) AS on_{i}" for i, pid in enumerate(CORE.values()))
    return con.sql(f"""
        WITH spot AS (
            SELECT s.*, g.season, g.playoffs, CASE WHEN shot_type LIKE '3%' THEN 1.5 ELSE 1 END AS val,
                   CASE WHEN zone LIKE '%Corner 3' THEN 'Corner 3' ELSE zone END AS area_name,
                   CASE WHEN zone = 'Restricted Area' THEN 0
                        WHEN zone LIKE '%Corner 3' THEN 0
                        ELSE least(distance, 32) // 2 END AS band
            FROM shots s JOIN games g USING (game_id)),
        league AS (
            SELECT season, area_name, shot_type, band, avg(made * val) AS quality, count(*) AS n
            FROM spot WHERE team_id <> {GSW} GROUP BY ALL)
        SELECT spot.game_id, spot.season, spot.playoffs, spot.player_id, p.name AS shooter, distance, made,
               made * val AS efg, quality, made * val - quality AS making,
               (zone = 'Restricted Area')::INT AS rim, (val = 1.5)::INT AS three,
               (area_name = 'Corner 3')::INT AS corner, (e.type = 1 AND e.p2 IS NOT NULL)::INT AS assisted,
               e.period >= 4 AND abs(m.margin) >= 15 AS garbage, {flags}
        FROM spot
        JOIN league USING (season, area_name, shot_type, band)
        JOIN events e ON e.game_id = spot.game_id AND e.eventnum = spot.eventnum
        JOIN team_stints t ON t.game_id = e.game_id AND t.stint = e.stint AND t.team_id = {GSW}
        JOIN (SELECT game_id, stint, coalesce(sum(home_pts - away_pts) OVER (PARTITION BY game_id ORDER BY stint
                  ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING), 0) AS margin FROM stints) m
             ON m.game_id = e.game_id AND m.stint = e.stint
        JOIN players p ON p.player_id = spot.player_id
        WHERE spot.team_id = {GSW}""").df()


def matched(d, star, measure, weights=None):
    """Average with-minus-without difference inside matched groups."""
    others = [f"on_{i}" for i in range(4) if i != star]
    key = d.groupby(["season", "playoffs", "player_id", *others], sort=False).ngroup().to_numpy()
    on = d[f"on_{star}"].to_numpy(bool)
    y = d[measure].to_numpy(float)
    w = np.ones(len(d)) if weights is None else weights
    size = key.max() + 1
    n1, n0 = np.bincount(key, w * on, size), np.bincount(key, w * ~on, size)
    s1, s0 = np.bincount(key, w * on * y, size), np.bincount(key, w * ~on * y, size)
    ok = (n1 > 0) & (n0 > 0)
    k = n1[ok] * n0[ok] / (n1[ok] + n0[ok])
    return np.sum(k * (s1[ok] / n1[ok] - s0[ok] / n0[ok])) / k.sum(), int(n1[ok].sum()), int(n0[ok].sum())


def with_error(d, star, measure, rng):
    """Same, plus a standard error from resampling whole real games."""
    est, n1, n0 = matched(d, star, measure)
    codes, games = pd.factorize(d.game_id)
    draws = [matched(d, star, measure, rng.multinomial(len(games), np.full(len(games), 1 / len(games)))[codes].astype(float))[0]
             for _ in range(DRAWS)]
    return est, float(np.std(draws)), n1, n0


def robustness(shots):
    """Teammates' eFG% effect of Curry and Klay under different cuts of the data."""
    core_ids = set(CORE.values())
    cuts = {
        "main": lambda d, o: d,
        "other splash brother on": lambda d, o: d[d[f"on_{o}"]],
        "other splash brother off": lambda d, o: d[~d[f"on_{o}"]],
        "role players' shots only": lambda d, o: d[~d.player_id.isin(core_ids)],
        "regular season only": lambda d, o: d[~d.playoffs],
        "no garbage time": lambda d, o: d[~d.garbage],
    }
    rows = []
    for label, seasons in WINDOWS.items():
        era = shots[shots.season.isin(seasons)]
        for star, other in ((0, 1), (1, 0)):
            mates = era[era.player_id != list(CORE.values())[star]]
            for cut, pick in cuts.items():
                est, se, n1, n0 = with_error(pick(mates, other), star, "efg", np.random.default_rng(0))
                rows.append(dict(window=label, star=list(CORE)[star], cut=cut, efg=round(100 * est, 1),
                                 se=round(100 * se, 1), shots_with=n1, shots_without=n0))
    return rows


def save(name, rows):
    with (ROOT / "results" / f"shots_{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    shots = load(con)
    print(f"{len(shots):,} Warriors shots")

    # Published checks: shooting lines and team eFG% on/off.
    with (REFERENCE / "published_shooting.csv").open() as f:
        ref = list(csv.DictReader(f))
    checks = []
    for r in ref:
        d = shots[(shots.season == int(r["season"])) & ~shots.playoffs]
        star = list(CORE).index(r["player"])
        if r["metric"].startswith("team_efg"):
            d = d[d[f"on_{star}"] == (r["metric"] == "team_efg_on")]
            ours = d.efg.mean() * 100
        else:
            d = d[d.player_id == CORE[r["player"]]]
            ours = (d[d.three == 1] if r["metric"] == "three_pct" else d).made.mean() * 100
        checks.append(dict(season=season_label(int(r["season"])), player=r["player"], metric=r["metric"],
                           published=float(r["published"]), ours=round(ours, 1),
                           gap=round(ours - float(r["published"]), 1), source=r["source"], url=r["url"]))
    save("check", checks)
    off = [c for c in checks if abs(c["gap"]) > 0.35]
    print(f"published checks: {len(checks) - len(off)} of {len(checks)} within 0.35 points", *off, sep="\n  ")

    shots = shots[shots.distance < HEAVE]
    names = [c.split()[-1] for c in CORE]
    plain, fair, duo, own = [], [], [], []
    for label, seasons in WINDOWS.items():
        era = shots[shots.season.isin(seasons)]
        for i, (star, pid) in enumerate(CORE.items()):
            if i == 3 and label not in ("2016-19 with Durant",):
                continue
            mates = era[era.player_id != pid]
            on, no = mates[mates[f"on_{i}"]], mates[~mates[f"on_{i}"]]
            plain.append(dict(window=label, star=star, shots_with=len(on), shots_without=len(no),
                              efg_with=round(on.efg.mean() * 100, 1), efg_without=round(no.efg.mean() * 100, 1),
                              quality_with=round(on.quality.mean() * 100, 1), quality_without=round(no.quality.mean() * 100, 1)))
            row = dict(window=label, star=star)
            for m in ("efg", "quality", "making", "rim", "three", "corner"):
                est, se, n1, n0 = with_error(mates, i, m, np.random.default_rng(0))
                row[m], row[f"{m}_se"] = round(100 * est, 1), round(100 * se, 1)
            row["shots_with"], row["shots_without"] = n1, n0
            fair.append(row)
            for j, (other, oid) in enumerate(CORE.items()):
                if i == j or (j == 3 and label != "2016-19 with Durant"):
                    continue
                his = era[era.player_id == oid]
                r = dict(window=label, shooter=other, star=star)
                for m in ("efg", "quality", "making"):
                    est, se, n1, n0 = with_error(his, i, m, np.random.default_rng(0))
                    r[m], r[f"{m}_se"] = round(100 * est, 1), round(100 * se, 1)
                r["shots_with"], r["shots_without"] = n1, n0
                duo.append(r)
            mine = era[era.player_id == pid]
            made3 = mine[(mine.three == 1) & (mine.made == 1)]
            own.append(dict(window=label, player=star, shots=len(mine), three_share=round(mine.three.mean() * 100, 1),
                            three_pct=round(mine[mine.three == 1].made.mean() * 100, 1),
                            efg=round(mine.efg.mean() * 100, 1), quality=round(mine.quality.mean() * 100, 1),
                            making=round(mine.making.mean() * 100, 1),
                            threes_assisted=round(made3.assisted.mean() * 100, 1)))
        print(label, "done", flush=True)
    for name, rows in (("plain", plain), ("matched", fair), ("star_pairs", duo), ("own", own),
                       ("robustness", robustness(shots))):
        save(name, rows)
        print("\n" + name)
        print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
