"""Step 5: Warriors net rating for every on/off combination of the core four.

Writes results/combos.csv and results/one_without_other.csv. The +/- column is one standard error from resampling
whole games, so it reflects how much a combination's number moves by luck.
"""
import csv
from itertools import product

import duckdb
import numpy as np

from .config import CORE, DB, GSW, ROOT

ERAS = {
    "2014-16 before Durant": (2014, 2015),
    "2016-19 with Durant": (2016, 2017, 2018),
    "2021-22 title": (2021,),
}
DRAWS = 2000


def net(t):
    return 100 * t[..., 0] / t[..., 2] - 100 * t[..., 1] / t[..., 3]


def game_table(con, seasons, playoffs=None):
    """Points and possessions per game and per combination: {combo: array[game, 5]}."""
    flags = ", ".join(f"list_contains(lineup, {pid}) AS f{i}" for i, pid in enumerate(CORE.values()))
    where = "" if playoffs is None else f"AND playoffs = {playoffs}"
    rows = con.sql(f"""SELECT f0, f1, f2, f3, game_id, sum(pts), sum(opp_pts), sum(poss), sum(opp_poss), sum(seconds) / 60
        FROM (SELECT *, {flags} FROM team_stints WHERE team_id = {GSW} AND season IN {tuple(seasons) + (0,)} {where})
        GROUP BY ALL""").fetchall()
    games = {g: i for i, g in enumerate(sorted({r[4] for r in rows}))}
    out = {}
    for r in rows:
        out.setdefault(r[:4], np.zeros((len(games), 5)))[games[r[4]]] = [float(x) for x in r[5:]]
    return out


def summarise(t, rng):
    total = t.sum(0)
    picks = rng.integers(0, len(t), (DRAWS, len(t)))
    counts = np.stack([np.bincount(p, minlength=len(t)) for p in picks])
    boot = counts @ t
    ok = (boot[:, 2] > 0) & (boot[:, 3] > 0)
    return total[4], net(total), np.std(net(boot[ok]))


def one_without_other(con):
    """Each ordered pair: the first player on court while the second sits."""
    rows, names = [], list(CORE)
    for era, seasons in ERAS.items():
        table = game_table(con, seasons)
        for i, a in enumerate(names):
            for j, b in enumerate(names):
                match = [t for combo, t in table.items() if combo[i] and not combo[j]]
                if i == j or not match or not any(c[j] for c in table):
                    continue
                minutes, n, se = summarise(sum(match), np.random.default_rng(0))
                rows.append(dict(era=era, on_court=a, off_court=b, minutes=round(minutes), net=round(n, 1), se=round(se, 1)))
    with (ROOT / "results" / "one_without_other.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['era']:24}{r['on_court']:16} without {r['off_court']:16}{r['minutes']:6}{r['net']:8.1f} ± {r['se']:.1f}")


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    names = [n.split()[-1] for n in CORE]
    rows = []
    for era, seasons in ERAS.items():
        for part, po in (("all games", None), ("regular", False), ("playoffs", True)):
            table = game_table(con, seasons, po)
            for combo in sorted(product((True, False), repeat=4), reverse=True):
                if combo not in table:
                    continue
                rng = np.random.default_rng(0)
                minutes, n, se = summarise(table[combo], rng)
                on = " + ".join(x for x, f in zip(names, combo) if f) or "none of them"
                rows.append(dict(era=era, games=part, on_court=on, minutes=round(minutes), net=round(n, 1), se=round(se, 1)))
    folder = ROOT / "results"
    folder.mkdir(exist_ok=True)
    with (folder / "combos.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        if r["games"] == "all games":
            print(f"{r['era']:24}{r['on_court']:36}{r['minutes']:6}{r['net']:8.1f} ± {r['se']:.1f}")
    one_without_other(con)


if __name__ == "__main__":
    main()
