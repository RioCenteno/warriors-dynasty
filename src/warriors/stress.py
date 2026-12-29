"""Step 7: try to break the ridge results. Writes results/stress_*.csv.

1. recovery     Simulate games on the real lineups with known player effects, refit,
                and see how close the model gets, including a world where Klay
                Thompson really is a star.
2. settings     Refit with other penalties, without garbage time, regular season only.
3. pairs        Add a bonus term for each pair of the core four: is any duo worth
                more than its two players added together?
4. fit          Does the model reproduce the raw net rating of each combination?
"""
import csv
from itertools import combinations

import duckdb
import numpy as np
from scipy.linalg import cho_solve

from .combos import ERAS, net
from .config import CORE, DB, GSW, ROOT
from .ridge import Fit, WINDOWS, load

DRAWS = 200


def save(name, rows):
    with (ROOT / "results" / f"stress_{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def recovery(label, df, fit, rng):
    """Truth: league effects drawn from the model's own prior, core four set by hand."""
    p = len(fit.ids)
    at = {c: int(np.searchsorted(fit.ids, i)) for c, i in CORE.items() if i in fit.ids}
    prior_sd = np.sqrt(fit.sigma2 / fit.lam)
    worlds = {
        "as estimated": {c: (fit.beta[i], fit.beta[p + i]) for c, i in at.items()},
        "Klay equals Curry": {c: (6.0, 2.0) if c in ("Stephen Curry", "Klay Thompson") else
                              (fit.beta[i], fit.beta[p + i]) for c, i in at.items()},
    }
    rows = []
    for world, truth in worlds.items():
        est = {c: [] for c in truth}
        inside = {c: 0 for c in truth}
        sds = {c: fit.contrast(fit.vector({CORE[c]: 1}))[1] for c in truth}
        for _ in range(DRAWS):
            beta = np.r_[rng.normal(0, prior_sd, 2 * p), fit.beta[-1]]
            for c, (o, d) in truth.items():
                beta[at[c]], beta[p + at[c]] = o, d
            y = fit.X @ beta + rng.normal(0, 1, len(fit.w)) * np.sqrt(fit.sigma2 / fit.w)
            b = cho_solve(fit.chol, fit.X.T @ (fit.w * y))
            for c, (o, d) in truth.items():
                e = b[at[c]] + b[p + at[c]]
                est[c].append(e)
                inside[c] += abs(e - o - d) <= 2 * sds[c]
        curry, klay = np.array(est["Stephen Curry"]), np.array(est["Klay Thompson"])
        for c, (o, d) in truth.items():
            rows.append(dict(window=label, world=world, player=c, true_net=round(o + d, 1),
                             average_estimate=round(np.mean(est[c]), 1), spread=round(np.std(est[c]), 1),
                             within_2sd=round(inside[c] / DRAWS, 2),
                             actual_estimate=round(fit.beta[at[c]] + fit.beta[p + at[c]], 1),
                             share_curry_beats_klay_by_observed_gap=round(float(np.mean(curry - klay >= (
                                 sum(fit.beta[[at["Stephen Curry"], p + at["Stephen Curry"]]])
                                 - sum(fit.beta[[at["Klay Thompson"], p + at["Klay Thompson"]]])))), 3)))
    return rows


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    rng = np.random.default_rng(1)
    rec, settings, pairs, fits = [], [], [], []
    for label, seasons in WINDOWS.items():
        df = load(con, seasons)
        fit = Fit(df)
        if len(seasons) < 8:
            rec += recovery(label, df, fit, rng)

        versions = {
            "main": fit,
            "half the penalty": Fit(df, fit.lam / 2),
            "double the penalty": Fit(df, fit.lam * 2),
            "no garbage time": Fit(load(con, seasons, garbage=False), fit.lam),
            "regular season only": Fit(load(con, seasons, playoffs=False), fit.lam),
        }
        for v, f in versions.items():
            row = dict(window=label, version=v)
            for c, pid in CORE.items():
                row[c] = round(f.contrast(f.vector({pid: 1}))[0], 1)
            settings.append(row)

        duos = list(combinations(CORE.items(), 2))
        if label.startswith("2014-16") or label.startswith("2021"):
            duos = [d for d in duos if "Kevin Durant" not in (d[0][0], d[1][0])]
        pf = Fit(df, fit.lam, pairs=[(a[1], b[1]) for a, b in duos])
        for k, (a, b) in enumerate(duos):
            bonus, sd = pf.contrast(pf.pair_vector(k))
            pairs.append(dict(window=label, pair=f"{a[0].split()[-1]} + {b[0].split()[-1]}",
                              bonus=round(bonus, 1), sd=round(sd, 1)))

        if label in ERAS:
            f = fit
            pred = f.mean + f.X @ f.beta
            # Rows are home offense first, then away offense, in stint order.
            poss = np.r_[df.home_poss, df.away_poss].astype(float)
            pts = np.r_[df.home_pts, df.away_pts].astype(float)
            keep = (poss > 0) | (pts > 0)
            full = np.zeros(len(poss))
            full[keep] = pred * f.w / 100
            n = len(df)
            teams = dict(con.sql("SELECT game_id, home_team FROM games").fetchall())
            at_home = np.array([teams[g] == GSW for g in df.game_id])
            away = dict(con.sql("SELECT game_id, away_team FROM games").fetchall())
            gsw = at_home | np.array([away[g] == GSW for g in df.game_id])
            tally = {}
            for i in np.flatnonzero(gsw):
                five = set(df.home_lineup[i] if at_home[i] else df.away_lineup[i])
                combo = tuple(pid in five for pid in CORE.values())
                own, opp = (i, n + i) if at_home[i] else (n + i, i)
                t = tally.setdefault(combo, np.zeros(7))
                t += [pts[own], pts[opp], poss[own], poss[opp], full[own], full[opp], df.seconds[i] / 60]
            for combo, t in sorted(tally.items(), reverse=True):
                on = " + ".join(c.split()[-1] for c, x in zip(CORE, combo) if x) or "none of them"
                model = net(np.array([t[4], t[5], t[2], t[3]]))
                fits.append(dict(window=label, on_court=on, minutes=round(t[6]), actual=round(net(t), 1), model=round(model, 1)))
        print(label, "done", flush=True)
    for name, rows in (("recovery", rec), ("settings", settings), ("pairs", pairs), ("fit", fits)):
        save(name, rows)
        print("\n" + name)
        for r in rows:
            print("  ", *r.values(), sep="  ")


if __name__ == "__main__":
    main()
