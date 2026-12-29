"""Step 2c: turn the raw files into DuckDB tables.

games    one row per game, with final score from the log and from our own count
events   one row per logged event, with the ten players credited for it
stints   one row per unbroken stretch with the same ten players
issues   every place the lineup logic had to guess or could not reconcile
shots    NBA shot locations, joinable to events on game_id + eventnum
players  id to name
"""
import csv
from multiprocessing import Pool

import duckdb
import pandas as pd

from .config import DB, RAW, SEASONS, file_stem
from .lineups import Event, FOUL, FT, track
from .possessions import points, possession_ends

COLS = ["GAME_ID", "EVENTNUM", "EVENTMSGTYPE", "EVENTMSGACTIONTYPE", "PERIOD", "PCTIMESTRING",
        "HOMEDESCRIPTION", "VISITORDESCRIPTION", "SCORE",
        "PERSON1TYPE", "PLAYER1_ID", "PLAYER1_NAME", "PLAYER1_TEAM_ID",
        "PERSON2TYPE", "PLAYER2_ID", "PLAYER2_NAME", "PLAYER2_TEAM_ID",
        "PERSON3TYPE", "PLAYER3_ID", "PLAYER3_NAME", "PLAYER3_TEAM_ID"]


def num(x) -> int:
    return int(float(x)) if x not in ("", None) else 0


def period_length(period: int) -> int:
    return 720 if period <= 4 else 300


def read_games(path):
    """Read one log file. The source repeats some events (same game and event
    number), which would double count their points, so only the first is kept."""
    games, names, seen, repeats = {}, {}, {}, {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            key, body = (r["GAME_ID"], r["EVENTNUM"]), tuple(r[c] for c in COLS)
            if key in seen:
                gid = int(r["GAME_ID"])
                same, changed = repeats.get(gid, (0, 0))
                repeats[gid] = (same + (seen[key] == body), changed + (seen[key] != body))
                continue
            seen[key] = body
            m, s = r["PCTIMESTRING"].split(":")
            games.setdefault(int(r["GAME_ID"]), []).append(Event(
                num(r["EVENTNUM"]), num(r["EVENTMSGTYPE"]), num(r["EVENTMSGACTIONTYPE"]),
                num(r["PERIOD"]), int(m) * 60 + int(float(s)),
                r["HOMEDESCRIPTION"], r["VISITORDESCRIPTION"], r["SCORE"],
                num(r["PERSON1TYPE"]), num(r["PLAYER1_ID"]), num(r["PLAYER1_TEAM_ID"]),
                num(r["PERSON2TYPE"]), num(r["PLAYER2_ID"]), num(r["PLAYER2_TEAM_ID"]),
                num(r["PERSON3TYPE"]), num(r["PLAYER3_ID"]), num(r["PLAYER3_TEAM_ID"])))
            for k in "123":
                if num(r[f"PERSON{k}TYPE"]) in (4, 5):
                    names[num(r[f"PLAYER{k}_ID"])] = r[f"PLAYER{k}_NAME"]
    return games, names, repeats


def home_away(events):
    home = next(e.t1 for e in events if e.p1t == 4 and e.t1)
    away = next(e.t1 for e in events if e.p1t == 5 and e.t1)
    return home, away


def process_game(game_id, season, playoffs, events):
    home, away = home_away(events)
    rows, issues = track(events, (home, away))
    events = [e for e, _ in rows]
    ends = possession_ends(events, (home, away))

    ev_out, stints = [], []
    current = None
    foul = None  # (period, clock, stint index) of the latest foul
    totals = {home: 0, away: 0}
    for i, (e, on) in enumerate(rows):
        key = (e.period, on[home], on[away])
        if current != key:
            if stints and stints[-1]["period"] == e.period:
                stints[-1]["end"] = e.secs
            stints.append(dict(period=e.period, start=e.secs if stints and stints[-1]["period"] == e.period
                               else period_length(e.period), end=0, home=on[home], away=on[away],
                               pts={home: 0, away: 0}, poss={home: 0, away: 0}))
            current = key
        idx = len(stints) - 1
        if e.type == FOUL:
            foul = (e.period, e.secs, idx)
        # Free throws belong to the players on court when the foul was called.
        if e.type == FT and foul and foul[:2] == (e.period, e.secs):
            idx = foul[2]
        credit = stints[idx]
        pts = points(e)
        team = e.t1 if e.t1 in totals else None
        if pts:
            totals[team] += pts
            credit["pts"][team] += pts
        if ends[i]:
            credit["poss"][ends[i]] += 1
        ev_out.append((game_id, i, e.num, e.period, e.secs, e.type, e.action, team,
                       e.p1 if e.p1t in (4, 5) else None, e.p2 or None, e.p3 or None,
                       pts, ends[i], e.home or e.away or None, idx))
    stint_out = [(game_id, k, s["period"], s["start"], s["end"], s["start"] - s["end"],
                  sorted(s["home"]), sorted(s["away"]), s["pts"][home], s["pts"][away],
                  s["poss"][home], s["poss"][away]) for k, s in enumerate(stints)]
    # Highest score logged, not the last one: a few games end with a stale score.
    logged = [tuple(map(int, e.score.split(" - "))) for e in events if e.score]
    log_away, log_home = max(a for a, _ in logged), max(h for _, h in logged)
    game = (game_id, season, playoffs, home, away, log_home, log_away, totals[home], totals[away],
            max(e.period for e in events))
    return game, ev_out, stint_out, [(game_id, *x) for x in issues]


def process_file(job):
    season, playoffs = job
    stem = file_stem("nbastats", season, playoffs)
    games, names, repeats = read_games(RAW / stem / f"{stem}.csv")
    g, ev, st, iss = [], [], [], []
    for gid, events in games.items():
        a, b, c, d = process_game(gid, season, playoffs, events)
        g.append(a), ev.extend(b), st.extend(c), iss.extend(d)
        same, changed = repeats.get(gid, (0, 0))
        if same:
            iss.append((gid, None, None, "repeated_event_dropped", same))
        if changed:
            iss.append((gid, None, None, "conflicting_event_dropped", changed))
    frames = (
        pd.DataFrame(g, columns="game_id season playoffs home_team away_team log_home_pts log_away_pts home_pts away_pts periods".split()),
        pd.DataFrame(ev, columns="game_id seq eventnum period secs_left type action team_id p1 p2 p3 pts poss_end_team description stint".split())
        .astype({c: "Int64" for c in ("team_id", "p1", "p2", "p3", "poss_end_team")}),
        pd.DataFrame(st, columns="game_id stint period start_secs end_secs seconds home_lineup away_lineup home_pts away_pts home_poss away_poss".split()),
        pd.DataFrame(iss, columns="game_id period team_id issue detail".split())
        .astype({"period": "Int64", "team_id": "Int64"}),
    )
    return job, frames, names


def main() -> None:
    DB.unlink(missing_ok=True)
    con = duckdb.connect(str(DB))
    jobs = [(s, p) for s in SEASONS for p in (False, True)]
    names, started = {}, False
    with Pool(2) as pool:
        for job, frames, found in pool.imap(process_file, jobs):
            for table, df in zip(("games", "events", "stints", "issues"), frames):
                con.register("df", df)
                con.execute(f"{'INSERT INTO ' + table if started else 'CREATE TABLE ' + table + ' AS'} SELECT * FROM df")
                con.unregister("df")
            started = True
            names.update(found)
            print(job, len(frames[0]), "games", flush=True)
    con.register("df", pd.DataFrame(sorted(names.items()), columns=["player_id", "name"]))
    con.execute("CREATE TABLE players AS SELECT * FROM df")
    shot_files = [str(RAW / (st := file_stem("shotdetail", s, p)) / f"{st}.csv") for s, p in jobs]
    con.execute("""CREATE TABLE shots AS SELECT GAME_ID game_id, GAME_EVENT_ID eventnum, PLAYER_ID player_id,
        TEAM_ID team_id, SHOT_TYPE shot_type, ACTION_TYPE action_type, SHOT_ZONE_BASIC zone, SHOT_ZONE_AREA area,
        SHOT_DISTANCE distance, LOC_X x, LOC_Y y, SHOT_MADE_FLAG made,
        strptime(CAST(GAME_DATE AS VARCHAR), '%Y%m%d')::DATE game_date, HTM home, VTM away
        FROM read_csv(?, union_by_name=true)""", [shot_files])
    con.execute("""CREATE TABLE teams AS SELECT DISTINCT g.home_team team_id, s.home abbr
        FROM games g JOIN shots s USING (game_id)""")
    # One row per team per stint: the shape every on/off question needs.
    con.execute("""CREATE VIEW team_stints AS
        SELECT s.game_id, g.season, g.playoffs, s.stint, s.period, s.seconds, g.home_team team_id, g.away_team opp_id,
               s.home_lineup lineup, s.away_lineup opp_lineup, s.home_pts pts, s.away_pts opp_pts,
               s.home_poss poss, s.away_poss opp_poss FROM stints s JOIN games g USING (game_id)
        UNION ALL
        SELECT s.game_id, g.season, g.playoffs, s.stint, s.period, s.seconds, g.away_team, g.home_team,
               s.away_lineup, s.home_lineup, s.away_pts, s.home_pts, s.away_poss, s.home_poss
        FROM stints s JOIN games g USING (game_id)""")
    con.close()


if __name__ == "__main__":
    main()
