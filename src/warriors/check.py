"""Step 3: compare our numbers with published ones and write docs/VALIDATION.md.

Exact checks (scores, records, minutes) must match. Ratings use a tolerance,
because each site counts possessions its own way; NBA.com, Basketball-Reference
and 82games disagree with each other too. Exits with an error if a hard check fails.
"""
import csv
from collections import defaultdict

import duckdb

from .config import CORE, DB, GSW, RAW, REFERENCE, ROOT, SEASONS, file_stem, season_label

# Limits for a pass. Basketball-Reference and 82games re-time games from the log
# themselves, so their minutes differ slightly from the NBA's official ones.
LIMIT = {"minutes": 1.0, "plus_minus": 3, "ortg": 1.5, "drtg": 1.5, "net": 1.5}
OWN_CLOCK = {"Basketball-Reference", "82games"}


def split(con, season, playoffs, on, off, scope=""):
    """Warriors results with every player in `on` playing and none in `off`."""
    where = ["team_id = ?", "season = ?", "playoffs = ?"]
    args = [GSW, season, playoffs]
    for name in on:
        where.append("list_contains(lineup, ?)"), args.append(CORE[name])
    for name in off:
        where.append("NOT list_contains(lineup, ?)"), args.append(CORE[name])
    if scope == "before_finals":  # game ids are 4 YY 00 round series game
        where.append("(game_id // 100) % 10 < 4")
    elif scope:
        where.append("game_id IN (SELECT game_id FROM shots WHERE game_date = ?)"), args.append(scope)
    row = con.execute(f"""SELECT sum(seconds) / 60, sum(pts), sum(opp_pts), sum(poss), sum(opp_poss)
        FROM team_stints WHERE {' AND '.join(where)}""", args).fetchall()[0]
    minutes, pts, opp, poss, opp_poss = map(float, row)
    o, d = 100 * pts / poss, 100 * opp / opp_poss
    return dict(minutes=minutes, plus_minus=pts - opp, ortg=o, drtg=d, net=o - d)


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    out, failed = [], []

    def hard(label, ok, detail):
        out.append(f"| {label} | {detail} | {'pass' if ok else '**FAIL**'} |")
        if not ok:
            failed.append(label)

    out += ["# Validation", "", "Written by `python -m warriors.check`. Do not edit by hand.", "",
            "## Must match", "", "| Check | Result | |", "|---|---|---|"]
    n, bad = con.sql("""SELECT count(*), count(*) FILTER (home_pts <> log_home_pts OR away_pts <> log_away_pts)
        FROM games""").fetchall()[0]
    hard("Points we count = final score in the log", bad == 0, f"{n - bad:,} of {n:,} games")

    with (REFERENCE / "published_records.csv").open() as f:
        records = list(csv.DictReader(f))
    good = total = 0
    for r in records:
        for col, po in (("regular", False), ("playoffs", True)):
            if r[col]:
                w, l = con.execute("""SELECT count(*) FILTER (m > 0), count(*) FILTER (m < 0) FROM (
                    SELECT sum(pts) - sum(opp_pts) m FROM team_stints
                    WHERE team_id = ? AND season = ? AND playoffs = ? GROUP BY game_id)""",
                    [GSW, int(r["season"]), po]).fetchall()[0]
                total += 1
                good += f"{w}-{l}" == r[col]
    hard("Warriors win-loss records", good == total, f"{good} of {total} seasons and playoff runs")

    n, bad = con.sql("""SELECT count(*), count(*) FILTER (len(home_lineup) <> 5 OR len(away_lineup) <> 5
        OR seconds < 0) FROM stints""").fetchall()[0]
    gsw_bad = con.execute("""SELECT count(*) FROM team_stints WHERE team_id = ?
        AND (len(lineup) <> 5 OR len(opp_lineup) <> 5)""", [GSW]).fetchall()[0][0]
    hard("Exactly five players a side, Warriors games", gsw_bad == 0, f"{gsw_bad} bad stretches (league-wide: {bad} of {n:,})")
    secs = con.sql("""SELECT count(*) FROM (SELECT game_id, sum(seconds) s FROM stints GROUP BY 1) t
        JOIN games USING (game_id) WHERE s <> 2880 + 300 * (periods - 4)""").fetchall()[0][0]
    hard("Stretches add up to full game length", secs == 0, f"{secs} games off")

    files = [str(RAW / (st := file_stem("pbpstats", s, p)) / f"{st}.csv") for s in SEASONS for p in (False, True)]
    ours, theirs, mae = con.execute("""WITH p AS (
            SELECT GAMEID game_id, OPPONENT opp, count(*) n FROM (
                SELECT DISTINCT GAMEID, OPPONENT, PERIOD, STARTTIME, ENDTIME, EVENTS
                FROM read_csv(?, union_by_name = true)) GROUP BY 1, 2),
        m AS (SELECT s.game_id, t.abbr opp, sum(poss) n FROM team_stints s JOIN teams t ON t.team_id = s.opp_id GROUP BY 1, 2)
        SELECT sum(m.n), sum(p.n), avg(abs(m.n - p.n)) FROM p JOIN m USING (game_id, opp)""", [files]).fetchall()[0]
    gap = abs(ours / theirs - 1)
    hard("Possessions agree with pbpstats within 0.5%", gap < 0.005,
         f"{gap:.2%} apart overall, {mae:.2f} per team per game")

    with (REFERENCE / "published_onoff.csv").open() as f:
        rows = list(csv.DictReader(f))
    summary, detail = defaultdict(list), []
    for r in rows:
        on, off = [x for x in r["on"].split("|") if x], [x for x in r["off"].split("|") if x]
        ours = split(con, int(r["season"]), r["playoffs"] == "1", on, off, r["scope"])[r["metric"]]
        pub = float(r["published"])
        diff = ours - pub
        limit = LIMIT[r["metric"]]
        if r["metric"] == "minutes" and r["source"] in OWN_CLOCK:
            limit = 0.025 * pub
        ok = abs(diff) <= limit
        kind = r["metric"]
        if kind == "minutes":
            kind = "minutes (own clock)" if r["source"] in OWN_CLOCK else "minutes (official)"
        if kind == "plus_minus":
            kind = "plus-minus, single game" if r["scope"] else "plus-minus, full season"
        summary[(r["source"].split(" via ")[0], kind)].append((abs(diff), ok, diff))
        who = " + ".join(x.split()[-1] for x in on) + (" on" if on else "")
        who += (", " if on and off else "") + (" + ".join(x.split()[-1] for x in off) + " off" if off else "")
        when = season_label(int(r["season"])) + (" playoffs" if r["playoffs"] == "1" else "")
        when += {"": "", "before_finals": " before Finals"}.get(r["scope"], f" {r['scope']}")
        detail.append(f"| {when} | {who} | {r['metric']} | {pub:g} | {ours:.1f} | {diff:+.1f} | "
                      f"{'' if ok else '**outside**'} | [{r['source']}]({r['url'].replace('|', '%7C')}) |")
        if not ok:
            print("outside limit:", when, who, r["metric"], "published", pub, "ours", round(ours, 1), "-", r["source"])
        if not ok and kind in ("minutes (official)", "plus-minus, single game"):
            failed.append(f"{when} {who} {kind}")

    out += ["", "## Against published on/off numbers", "",
            "Pass limits: 1 minute (2.5% for sites that keep their own clock), 3 points of plus-minus, "
            "1.5 points per 100 possessions for ratings.", "",
            "| Source | Number | Compared | Within limit | Average gap | Average signed gap |", "|---|---|---|---|---|---|"]
    for (src, kind), v in sorted(summary.items()):
        out.append(f"| {src} | {kind} | {len(v)} | {sum(o for _, o, _ in v)} | "
                   f"{sum(d for d, _, _ in v) / len(v):.2f} | {sum(s for *_, s in v) / len(v):+.2f} |")
    issues = con.execute("""SELECT issue, count(*), count(*) FILTER (team_id = ?) FROM issues
        GROUP BY 1 ORDER BY 2 DESC""", [GSW]).fetchall()
    out += ["", "## Where the code had to guess or repair", "",
            "`repeated_event_dropped` belongs to a game, not a team, so its Warriors column is always 0.", "",
            "| Issue | League | Warriors |", "|---|---|---|"]
    out += [f"| {a} | {b} | {c} |" for a, b, c in issues]
    out += ["", "## Every comparison", "", "| When | Split | Number | Published | Ours | Gap | | Source |",
            "|---|---|---|---|---|---|---|---|", *detail, ""]
    (ROOT / "docs" / "VALIDATION.md").write_text("\n".join(out))
    print("\n".join(out[:out.index("## Every comparison")]))
    if failed:
        raise SystemExit("FAILED: " + "; ".join(failed))
    print("All hard checks passed.")


if __name__ == "__main__":
    main()
