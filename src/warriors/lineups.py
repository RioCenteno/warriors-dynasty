"""Step 2a: work out who was on court for every event in one game.

The NBA log records substitutions but not who starts each period, so starters
are inferred: anyone who does something, or is subbed out, before being subbed
in must have started. When that finds fewer than five, the gap is filled with
players who finished the previous period and is recorded as a guess.
"""
from collections import namedtuple

Event = namedtuple(
    "Event",
    "num type action period secs home away score p1t p1 t1 p2t p2 t2 p3t p3 t3",
)

MAKE, MISS, FT, REBOUND, TURNOVER, FOUL, SUB, EJECTION = 1, 2, 3, 4, 5, 6, 8, 11
# Technicals, delays, taunts and ejections can be charged to players on the bench.
BENCH_FOULS = {10, 11, 12, 13, 16, 18, 19, 25, 30}
ON_COURT_TYPES = {MAKE, MISS, FT, REBOUND, TURNOVER, FOUL, 7, 10}


def people(e):
    """(player, team) pairs for players named on an event."""
    for kind, pid, team in ((e.p1t, e.p1, e.t1), (e.p2t, e.p2, e.t2), (e.p3t, e.p3, e.t3)):
        if kind in (4, 5) and pid and team:
            yield pid, team


def must_be_on_court(e) -> bool:
    if e.type not in ON_COURT_TYPES:
        return False
    if e.type == FOUL and e.action in BENCH_FOULS:
        return False
    return not (e.type == FT and e.action in (16, 21, 22))


def period_starters(events, teams, previous):
    """Return {team: set of 5} plus a list of (team, players) that were guessed."""
    starters = {t: [] for t in teams}
    entered = {t: {} for t in teams}  # player -> clock at first sub in
    first_seen = {}
    for e in events:
        if e.type == SUB:
            out, into, team = e.p1, e.p2, e.t1
            if team not in starters:
                continue
            if out not in entered[team] and out not in starters[team]:
                starters[team].append(out)
                first_seen[out] = e.secs
            entered[team].setdefault(into, e.secs)
        elif must_be_on_court(e):
            for pid, team in people(e):
                if team in starters and pid not in entered[team] and pid not in starters[team]:
                    starters[team].append(pid)
                    first_seen[pid] = e.secs

    guesses = []
    for t in teams:
        found = starters[t]
        if len(found) > 5:
            # An event logged just ahead of the sub that brought the player on.
            late = [p for p in found if entered[t].get(p) == first_seen[p]]
            for p in late[: len(found) - 5]:
                found.remove(p)
        if len(found) < 5:
            pool = [p for p in previous.get(t, ()) if p not in found and p not in entered[t]]
            fill = pool[: 5 - len(found)]
            guesses.append((t, tuple(fill), len(pool), 5 - len(found)))
            found.extend(fill)
    return {t: set(starters[t]) for t in teams}, guesses


def track(events, teams):
    """Yield (event, {team: frozenset}) in order; also collect problems."""
    issues = []
    rows = []
    previous = {}
    by_period = {}
    for e in events:
        by_period.setdefault(e.period, []).append(e)
    for period in sorted(by_period):
        evs = by_period[period]
        on, guesses = period_starters(evs, teams, previous)
        for team, fill, pool, need in guesses:
            sure = pool == need
            issues.append((period, team, "starter_forced" if sure else "starter_guessed", len(fill)))
        for t in teams:
            if len(on[t]) != 5:
                issues.append((period, t, "bad_starter_count", len(on[t])))
        for e in evs:
            if e.type == SUB and e.t1 in on:
                if e.p1 in on[e.t1] and e.p2 not in on[e.t1]:
                    on[e.t1] = (on[e.t1] - {e.p1}) | {e.p2}
                else:
                    issues.append((period, e.t1, "impossible_sub", e.num))
            rows.append((e, {t: frozenset(on[t]) for t in teams}))
        previous = {t: sorted(on[t]) for t in teams}
    return rows, issues
