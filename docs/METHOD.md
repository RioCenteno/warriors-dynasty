# Method

Seasons are named by the year they start: `2014` is 2014-15.

## Rules

- **Who started a period.** The log doesn't say, so anyone who acts or is subbed out before being subbed in must have
  started. If that finds fewer than five, the gap is filled from the players who finished the previous period and
  logged in `issues`.
- **Possession.** Ends on a made shot (or the last free throw of an and-one), a made last free throw, a turnover, a
  defensive rebound, or the end of a period with more than two seconds left. Technical, flagrant and clear-path free
  throws don't end one.
- **Free throws** are credited to the ten players on court when the foul was called.
- **Net rating** is points per 100 possessions scored, minus the same allowed.

## Problems found in the raw data

| Problem | Effect | Fix |
|---|---|---|
| Some events are logged twice | Extra points in hundreds of games | Keep the first row per game and event number |
| Some missed free throws have a cut-off description with no "MISS" | One extra point in 27 games | Count a free throw only if the shooter's running total is shown |
| A few logs end on an old score | False alarms in the score check | Compare with the highest score logged |

An earlier attempt to fix the free throws, dropping any repeat of a player's running total, was wrong: it broke eight
games that were right. It was removed.

## Known limits

- NBA.com's offense and defense ratings both run about 2 points lower than ours, which points to it counting more
  possessions. Points, minutes and plus-minus match, and our possessions agree with pbpstats. Net rating is mostly
  unaffected. The mismatches are left visible in VALIDATION.md rather than hidden by a looser limit.
- Compare ratings only within this database. Don't mix them with ratings from another site.
- Small samples swing widely. Treat splits under about 500 minutes with care.
- 603 of 1,763,059 shots have no matching event, and 52 disagree on make or miss. Too few to matter for team totals.
- Raw on/off doesn't separate a player from his teammates.
- A few non-Warriors games have a stretch with four known players on one side. Leave those out of any lineup model.

## Tables in `data/warriors.duckdb`

| Table | One row per |
|---|---|
| `games` | Game, with final score |
| `events` | Logged event, with points, possession ending and stint |
| `stints` | Unbroken stretch with the same ten players |
| `team_stints` | Team per stint: use this for on/off questions |
| `shots` | Shot, with location. Joins to `events` on `game_id` and `eventnum` |
| `players`, `teams` | Player or team |
| `issues` | Place where the code guessed or repaired something |
