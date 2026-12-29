"""Step 2b: points and possession endings for each event.

A possession ends on a made shot (or the last free throw of an and-one), a made
last free throw, a turnover, a defensive rebound, or the end of a period.
Technical, flagrant and clear-path free throws do not end one, because the same
team keeps the ball.
"""
from .lineups import FT, MAKE, MISS, REBOUND, TURNOVER

LAST_FT = {10, 12, 15}


def text(e) -> str:
    return e.home or e.away or ""


def points(e) -> int:
    if e.type == MAKE:
        return 3 if " 3PT " in text(e) else 2
    if e.type == FT:
        # A made free throw always shows the shooter's running total. Some misses
        # have a truncated description without the word MISS, so don't rely on it.
        return 1 if "PTS)" in text(e) else 0
    return 0


def and_one(events, i) -> bool:
    """Does this made shot come with a free throw at the same moment?"""
    shot = events[i]
    for e in events[i + 1:]:
        if e.period != shot.period or e.secs != shot.secs:
            return False
        if e.type == FT and e.action == 10 and e.t1 == shot.t1:
            return True
    return False


def possession_ends(events, teams):
    """Return a list the length of events: team whose possession ended, or None."""
    ends = [None] * len(events)
    other = {teams[0]: teams[1], teams[1]: teams[0]}
    pending = None        # team with a live miss waiting for a rebound
    pending_i = None
    last_end = None       # (team, clock) of the last ending this period
    for i, e in enumerate(events):
        team = e.t1 if e.t1 in other else (e.p1 if e.p1 in other else None)
        done = None
        if e.type == MAKE:
            pending = None
            if not and_one(events, i):
                done = team
        elif e.type == MISS:
            pending, pending_i = team, i
        elif e.type == FT and e.action in LAST_FT:
            if points(e):
                done, pending = team, None
            else:
                pending, pending_i = team, i
        elif e.type == REBOUND and pending:
            if team and team != pending:
                done = pending
            if team:
                pending = None
        elif e.type == TURNOVER and e.action != 0:
            done, pending = team, None
        if done:
            ends[i] = done
            last_end = (done, e.secs)
        if e.type == 13:  # end of period
            if pending:
                ends[pending_i] = pending
            elif last_end and last_end[1] > 2:
                ends[i] = other[last_end[0]]
            pending = last_end = None
    return ends
