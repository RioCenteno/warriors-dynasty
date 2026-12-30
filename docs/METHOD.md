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

## Ridge regression

- **Model.** Points per 100 possessions in each stint, explained by five attackers, five defenders and home court,
  weighted by possessions. Every player in the league is included, regular season and playoffs together.
- **Reading an effect.** Points per 100 possessions compared with an average player, holding the other nine players
  fixed. The +/- is one standard deviation.
- **Penalty.** Chosen from a fixed list by predicting held-out games (10 folds): `results/ridge_penalty.csv`.
- **Dropped.** The few league-wide stretches with an incomplete lineup, and stretches with no possession.
- **Stars are understated.** The penalty pulls everyone toward average. In simulations a true +9 comes back as about +7.

What the stress tests show (`results/stress_*.csv`):

| Test | Result |
|---|---|
| Simulated seasons where Thompson equals Curry | A gap as big as the real one shows up in 4% of runs for 2014-16, none of 200 for 2016-19, 1% for 2021-22 |
| Half or double penalty, no garbage time, regular season only | Curry leads Thompson and Thompson is lowest of the four in every version |
| Bonus for a pair beyond its two players | Curry + Green is the largest in the pooled fit (3.8 ± 1.9); Curry + Thompson is 2.6 ± 1.9 |

Curry against Green in 2014-16 is not settled: Green is ahead in the main fit and Curry in the regular-season one.

## Why there is a model, and why there is a simulation

- **Everything we conclude comes from real games.** The simulation never feeds a finding.
- **The model** exists because published on/off numbers can't separate teammates. Thompson spent about three quarters of
  his 2014-16 minutes next to Curry, so his public on/off number is partly Curry's.
- **The simulation** tests the model, the way you test a scale with a known weight. In real life nobody knows a
  player's true value, so there's no answer key. In a made-up season there is, so we can see whether the model finds it.

## Matched shot comparison and ledger

- Both use counts of real shots and possessions, with no regression and no simulation.
- Shots are compared with and without a star only for the same shooter, season, stage and on/off status of the other
  three stars. The ledger does the same for whole possessions.
- **eFG%** counts a three as 1.5 twos. **Quality** is what the rest of the league shoots from the same spots that
  season. **Making** is the difference.
- The ledger uses `points = 2 x eFG% x shots + free throws made`, so its parts add up exactly to the total.
- The +/- is a standard error from resampling whole real games.
- "Without" means whoever Golden State played instead, which was often a good defender, not an average NBA player.
- Shot quality here is location only. How close the defender was isn't in this data.
- Role players and opponents still differ somewhat between the two sides.
- Team eFG% on/off and season shooting lines match published figures: `results/shots_check.csv`.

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
