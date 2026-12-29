"""Step 4: on/off table for the four core players, every season they played for Golden State.

Writes results/onoff_core.csv. These are raw splits: they do not separate a
player from the teammates he shared the floor with.
"""
import csv

import duckdb

from .check import split
from .config import CORE, DB, ROOT, SEASONS, season_label


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    folder = ROOT / "results"
    folder.mkdir(exist_ok=True)
    rows = []
    for name, pid in CORE.items():
        for s in SEASONS:
            for po in (False, True):
                played = con.execute("""SELECT coalesce(sum(seconds), 0) FROM team_stints WHERE season = ? AND playoffs = ?
                    AND team_id = 1610612744 AND list_contains(lineup, ?)""", [s, po, pid]).fetchall()[0][0]
                if not played:
                    continue
                on, off = split(con, s, po, [name], []), split(con, s, po, [], [name])
                rows.append(dict(player=name, season=season_label(s), playoffs=int(po),
                                 on_min=round(on["minutes"]), off_min=round(off["minutes"]),
                                 on_net=round(on["net"], 1), off_net=round(off["net"], 1),
                                 gap=round(on["net"] - off["net"], 1),
                                 offense_gap=round(on["ortg"] - off["ortg"], 1),
                                 defense_gap=round(off["drtg"] - on["drtg"], 1)))
    with (folder / "onoff_core.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(*r.values(), sep="\t")


if __name__ == "__main__":
    main()
