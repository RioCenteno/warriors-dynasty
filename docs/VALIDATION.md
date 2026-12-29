# Validation

Written by `python -m warriors.check`. Do not edit by hand.

## Must match

| Check | Result | |
|---|---|---|
| Points we count = final score in the log | 10,181 of 10,181 games | pass |
| Warriors win-loss records | 14 of 14 seasons and playoff runs | pass |
| Exactly five players a side, Warriors games | 0 bad stretches (league-wide: 27 of 507,922) | pass |
| Stretches add up to full game length | 0 games off | pass |
| Possessions agree with pbpstats within 0.5% | 0.04% apart overall, 0.12 per team per game | pass |

## Against published on/off numbers

Pass limits: 1 minute (2.5% for sites that keep their own clock), 3 points of plus-minus, 1.5 points per 100 possessions for ratings.

| Source | Number | Compared | Within limit | Average gap | Average signed gap |
|---|---|---|---|---|---|
| 82games | drtg | 4 | 4 | 0.91 | -0.91 |
| 82games | minutes (own clock) | 4 | 4 | 39.00 | +39.00 |
| 82games | net | 4 | 4 | 0.07 | +0.05 |
| 82games | ortg | 4 | 4 | 0.83 | -0.83 |
| Basketball-Reference | drtg | 14 | 14 | 0.27 | -0.00 |
| Basketball-Reference | minutes (own clock) | 14 | 14 | 8.54 | +7.95 |
| Basketball-Reference | net | 12 | 12 | 0.34 | -0.23 |
| Basketball-Reference | ortg | 14 | 14 | 0.40 | -0.15 |
| Box score | plus-minus, single game | 16 | 16 | 0.00 | +0.00 |
| NBA box scores | plus-minus, full season | 7 | 7 | 0.71 | +0.71 |
| NBA.com | drtg | 12 | 2 | 2.02 | +2.02 |
| NBA.com | minutes (official) | 16 | 16 | 0.23 | +0.06 |
| NBA.com | net | 17 | 16 | 0.64 | +0.30 |
| NBA.com | ortg | 15 | 1 | 2.58 | +2.58 |

## Where the code had to guess or repair

`repeated_event_dropped` belongs to a game, not a team, so its Warriors column is always 0.

| Issue | League | Warriors |
|---|---|---|
| repeated_event_dropped | 646 | 0 |
| starter_forced | 65 | 1 |
| starter_guessed | 20 | 1 |
| bad_starter_count | 3 | 0 |
| impossible_sub | 2 | 0 |

## Every comparison

| When | Split | Number | Published | Ours | Gap | | Source |
|---|---|---|---|---|---|---|---|
| 2017-18 | Curry on | minutes | 1631 | 1631.0 | +0.0 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Curry on | ortg | 120.6 | 122.8 | +2.2 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Curry on | drtg | 107.7 | 109.5 | +1.8 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Curry on | net | 13 | 13.3 | +0.3 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Curry off | minutes | 2315 | 2315.0 | -0.0 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Curry off | ortg | 105.7 | 107.8 | +2.1 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Curry off | drtg | 105.4 | 106.6 | +1.2 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Curry off | net | 0.3 | 1.2 | +0.9 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Thompson on | minutes | 2504 | 2504.2 | +0.2 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Thompson on | ortg | 112.6 | 115.5 | +2.9 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Thompson on | drtg | 105.6 | 107.5 | +1.9 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Thompson on | net | 7.1 | 8.0 | +0.9 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Thompson off | minutes | 1442 | 1441.8 | -0.2 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Thompson off | ortg | 108.9 | 112.2 | +3.3 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Thompson off | drtg | 105.9 | 108.5 | +2.6 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Thompson off | net | 3 | 3.7 | +0.7 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Durant on | minutes | 2325 | 2325.1 | +0.1 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Durant on | ortg | 115.9 | 118.0 | +2.1 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Durant on | drtg | 108.9 | 110.7 | +1.8 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Durant on | net | 7 | 7.2 | +0.2 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Durant off | minutes | 1621 | 1620.9 | -0.1 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Durant off | ortg | 106.2 | 108.8 | +2.6 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Durant off | drtg | 101.8 | 103.6 | +1.8 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Durant off | net | 4.3 | 5.2 | +0.9 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Green on | minutes | 2287 | 2286.8 | -0.2 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Green on | ortg | 111.9 | 114.8 | +2.9 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Green on | drtg | 105.2 | 107.5 | +2.3 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Green on | net | 6.7 | 7.3 | +0.6 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Green off | minutes | 1659 | 1659.2 | +0.2 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Green off | ortg | 110.7 | 113.5 | +2.8 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Green off | drtg | 105.8 | 108.3 | +2.5 | **outside** | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2017-18 | Green off | net | 4.9 | 5.2 | +0.3 |  | [NBA.com](https://www.nba.com/stats/team/1610612744/onoffcourt-summary?Season=2017-18&SeasonType=Regular+Season&dir=1&sort=DIFF_NET_RATING) |
| 2014-15 | Curry on | minutes | 2603 | 2613.4 | +10.4 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2015) |
| 2014-15 | Curry on | ortg | 116.6 | 116.5 | -0.1 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2015) |
| 2014-15 | Curry on | drtg | 99.9 | 100.1 | +0.2 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2015) |
| 2014-15 | Curry on | net | 16.7 | 16.4 | -0.3 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2015) |
| 2014-15 | Curry off | minutes | 1327 | 1332.6 | +5.6 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2015) |
| 2014-15 | Curry off | ortg | 102.2 | 101.6 | -0.6 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2015) |
| 2014-15 | Curry off | drtg | 103.6 | 104.0 | +0.4 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2015) |
| 2014-15 | Curry off | net | -1.4 | -2.4 | -1.0 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2015) |
| 2015-16 | Curry on | minutes | 2690 | 2700.1 | +10.1 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2016) |
| 2015-16 | Curry on | ortg | 119 | 119.0 | +0.0 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2016) |
| 2015-16 | Curry on | drtg | 101.1 | 101.2 | +0.1 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2016) |
| 2015-16 | Curry on | net | 18 | 17.8 | -0.2 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2016) |
| 2015-16 | Curry off | minutes | 1271 | 1275.9 | +4.9 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2016) |
| 2015-16 | Curry off | ortg | 105.4 | 104.5 | -0.9 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2016) |
| 2015-16 | Curry off | drtg | 110 | 109.6 | -0.4 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2016) |
| 2015-16 | Curry off | net | -4.6 | -5.1 | -0.5 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2016) |
| 2016-17 | Curry on | minutes | 2628 | 2638.7 | +10.7 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2017) |
| 2016-17 | Curry on | ortg | 121.1 | 121.4 | +0.3 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2017) |
| 2016-17 | Curry on | drtg | 103.9 | 104.2 | +0.3 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2017) |
| 2016-17 | Curry on | net | 17.1 | 17.1 | +0.0 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2017) |
| 2016-17 | Curry off | minutes | 1311 | 1317.3 | +6.3 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2017) |
| 2016-17 | Curry off | ortg | 104.8 | 103.7 | -1.1 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2017) |
| 2016-17 | Curry off | drtg | 104.8 | 105.0 | +0.2 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2017) |
| 2016-17 | Curry off | net | -0.1 | -1.3 | -1.2 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2017) |
| 2017-18 | Curry on | minutes | 1621 | 1631.0 | +10.0 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2018) |
| 2017-18 | Curry on | ortg | 122.7 | 122.8 | +0.1 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2018) |
| 2017-18 | Curry on | drtg | 109.6 | 109.5 | -0.1 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2018) |
| 2017-18 | Curry on | net | 13.2 | 13.3 | +0.1 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2018) |
| 2017-18 | Curry off | minutes | 2294 | 2315.0 | +21.0 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2018) |
| 2017-18 | Curry off | ortg | 108 | 107.8 | -0.2 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2018) |
| 2017-18 | Curry off | drtg | 107 | 106.6 | -0.4 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2018) |
| 2017-18 | Curry off | net | 1 | 1.2 | +0.2 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2018) |
| 2021-22 | Curry on | minutes | 2214 | 2211.2 | -2.8 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2022) |
| 2021-22 | Curry on | ortg | 115.8 | 116.0 | +0.2 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2022) |
| 2021-22 | Curry on | drtg | 105.7 | 105.9 | +0.2 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2022) |
| 2021-22 | Curry on | net | 10.1 | 10.1 | -0.0 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2022) |
| 2021-22 | Curry off | minutes | 1735 | 1734.8 | -0.2 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2022) |
| 2021-22 | Curry off | ortg | 110 | 109.7 | -0.3 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2022) |
| 2021-22 | Curry off | drtg | 109.9 | 109.8 | -0.1 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2022) |
| 2021-22 | Curry off | net | 0.1 | -0.2 | -0.3 |  | [Basketball-Reference](https://www.basketball-reference.com/players/c/curryst01/on-off/2022) |
| 2017-18 | Durant on | minutes | 2312 | 2325.1 | +13.1 |  | [Basketball-Reference](https://www.basketball-reference.com/players/d/duranke01/on-off/2018) |
| 2017-18 | Durant on | ortg | 117.6 | 118.0 | +0.4 |  | [Basketball-Reference](https://www.basketball-reference.com/players/d/duranke01/on-off/2018) |
| 2017-18 | Durant on | drtg | 110.6 | 110.7 | +0.1 |  | [Basketball-Reference](https://www.basketball-reference.com/players/d/duranke01/on-off/2018) |
| 2017-18 | Durant on | net | 7 | 7.2 | +0.2 |  | [Basketball-Reference](https://www.basketball-reference.com/players/d/duranke01/on-off/2018) |
| 2017-18 | Durant off | minutes | 1603 | 1620.9 | +17.9 |  | [Basketball-Reference](https://www.basketball-reference.com/players/d/duranke01/on-off/2018) |
| 2017-18 | Durant off | ortg | 109.5 | 108.8 | -0.7 |  | [Basketball-Reference](https://www.basketball-reference.com/players/d/duranke01/on-off/2018) |
| 2017-18 | Durant off | drtg | 104.4 | 103.6 | -0.8 |  | [Basketball-Reference](https://www.basketball-reference.com/players/d/duranke01/on-off/2018) |
| 2017-18 | Durant off | net | 5.1 | 5.2 | +0.1 |  | [Basketball-Reference](https://www.basketball-reference.com/players/d/duranke01/on-off/2018) |
| 2017-18 playoffs | Durant on | minutes | 802 | 807.4 | +5.4 |  | [Basketball-Reference](https://www.basketball-reference.com/players/d/duranke01/on-off/2018) |
| 2017-18 playoffs | Durant on | ortg | 116.9 | 117.4 | +0.5 |  | [Basketball-Reference](https://www.basketball-reference.com/players/d/duranke01/on-off/2018) |
| 2017-18 playoffs | Durant on | drtg | 104.4 | 104.3 | -0.1 |  | [Basketball-Reference](https://www.basketball-reference.com/players/d/duranke01/on-off/2018) |
| 2021-22 playoffs | Thompson on | minutes | 793 | 791.8 | -1.2 |  | [Basketball-Reference](https://www.basketball-reference.com/players/t/thompkl01/on-off/2022) |
| 2021-22 playoffs | Thompson on | ortg | 115.3 | 115.6 | +0.3 |  | [Basketball-Reference](https://www.basketball-reference.com/players/t/thompkl01/on-off/2022) |
| 2021-22 playoffs | Thompson on | drtg | 112.9 | 113.1 | +0.2 |  | [Basketball-Reference](https://www.basketball-reference.com/players/t/thompkl01/on-off/2022) |
| 2017-18 | Thompson on | minutes | 2458 | 2504.2 | +46.2 |  | [82games](http://www.82games.com/1718/17GSW6.HTM) |
| 2017-18 | Thompson on | ortg | 116 | 115.5 | -0.5 |  | [82games](http://www.82games.com/1718/17GSW6.HTM) |
| 2017-18 | Thompson on | drtg | 108.1 | 107.5 | -0.6 |  | [82games](http://www.82games.com/1718/17GSW6.HTM) |
| 2017-18 | Thompson on | net | 7.9 | 8.0 | +0.1 |  | [82games](http://www.82games.com/1718/17GSW6.HTM) |
| 2017-18 | Thompson off | minutes | 1410 | 1441.8 | +31.8 |  | [82games](http://www.82games.com/1718/17GSW6.HTM) |
| 2017-18 | Thompson off | ortg | 113.4 | 112.2 | -1.2 |  | [82games](http://www.82games.com/1718/17GSW6.HTM) |
| 2017-18 | Thompson off | drtg | 109.7 | 108.5 | -1.2 |  | [82games](http://www.82games.com/1718/17GSW6.HTM) |
| 2017-18 | Thompson off | net | 3.7 | 3.7 | -0.0 |  | [82games](http://www.82games.com/1718/17GSW6.HTM) |
| 2017-18 | Durant on | minutes | 2284 | 2325.1 | +41.1 |  | [82games](http://www.82games.com/1718/17GSW10.HTM) |
| 2017-18 | Durant on | ortg | 118.4 | 118.0 | -0.4 |  | [82games](http://www.82games.com/1718/17GSW10.HTM) |
| 2017-18 | Durant on | drtg | 111.3 | 110.7 | -0.6 |  | [82games](http://www.82games.com/1718/17GSW10.HTM) |
| 2017-18 | Durant on | net | 7.2 | 7.2 | +0.0 |  | [82games](http://www.82games.com/1718/17GSW10.HTM) |
| 2017-18 | Durant off | minutes | 1584 | 1620.9 | +36.9 |  | [82games](http://www.82games.com/1718/17GSW10.HTM) |
| 2017-18 | Durant off | ortg | 110 | 108.8 | -1.2 |  | [82games](http://www.82games.com/1718/17GSW10.HTM) |
| 2017-18 | Durant off | drtg | 104.9 | 103.6 | -1.3 |  | [82games](http://www.82games.com/1718/17GSW10.HTM) |
| 2017-18 | Durant off | net | 5.1 | 5.2 | +0.1 |  | [82games](http://www.82games.com/1718/17GSW10.HTM) |
| 2014-15 | Green on | ortg | 113.1 | 114.8 | +1.7 | **outside** | [NBA.com](https://www.nba.com/stats/player/203110) |
| 2014-15 | Green on | drtg | 97.3 | 98.9 | +1.6 | **outside** | [NBA.com](https://www.nba.com/stats/player/203110) |
| 2014-15 | Green on | net | 15.8 | 15.9 | +0.1 |  | [NBA.com](https://www.nba.com/stats/player/203110) |
| 2015-16 | Green on | ortg | 117 | 118.7 | +1.7 | **outside** | [NBA.com](https://www.nba.com/stats/player/203110) |
| 2015-16 | Green on | drtg | 99.1 | 100.4 | +1.3 |  | [NBA.com](https://www.nba.com/stats/player/203110) |
| 2015-16 | Green on | net | 18 | 18.3 | +0.3 |  | [NBA.com](https://www.nba.com/stats/player/203110) |
| 2016-17 | Green on | ortg | 116.2 | 118.6 | +2.4 | **outside** | [NBA.com](https://www.nba.com/stats/player/203110) |
| 2016-17 | Green on | drtg | 100.9 | 102.7 | +1.8 | **outside** | [NBA.com](https://www.nba.com/stats/player/203110) |
| 2016-17 | Green on | net | 15.3 | 15.8 | +0.5 |  | [NBA.com](https://www.nba.com/stats/player/203110) |
| 2018-19 | Curry + Thompson + Green + Durant on | minutes | 1091 | 1091.0 | -0.0 |  | [NBA.com via Bleacher Report](https://bleacherreport.com/articles/2837639-og-warriors-are-rolling-but-dont-overlook-kevin-durants-value-in-nba-finals) |
| 2018-19 | Curry + Thompson + Green + Durant on | net | 16.6 | 15.3 | -1.3 |  | [NBA.com via Bleacher Report](https://bleacherreport.com/articles/2837639-og-warriors-are-rolling-but-dont-overlook-kevin-durants-value-in-nba-finals) |
| 2018-19 | Curry + Thompson + Green on, Durant off | minutes | 141 | 141.5 | +0.5 |  | [NBA.com via Bleacher Report](https://bleacherreport.com/articles/2837639-og-warriors-are-rolling-but-dont-overlook-kevin-durants-value-in-nba-finals) |
| 2018-19 | Curry + Thompson + Green on, Durant off | net | 5.9 | 7.3 | +1.4 |  | [NBA.com via Bleacher Report](https://bleacherreport.com/articles/2837639-og-warriors-are-rolling-but-dont-overlook-kevin-durants-value-in-nba-finals) |
| 2018-19 playoffs before Finals | Curry + Thompson + Green + Durant on | minutes | 277 | 277.2 | +0.2 |  | [NBA.com via Bleacher Report](https://bleacherreport.com/articles/2837639-og-warriors-are-rolling-but-dont-overlook-kevin-durants-value-in-nba-finals) |
| 2018-19 playoffs before Finals | Curry + Thompson + Green + Durant on | net | 4.9 | 3.3 | -1.6 | **outside** | [NBA.com via Bleacher Report](https://bleacherreport.com/articles/2837639-og-warriors-are-rolling-but-dont-overlook-kevin-durants-value-in-nba-finals) |
| 2018-19 playoffs before Finals | Curry + Thompson + Green on, Durant off | minutes | 162 | 162.4 | +0.4 |  | [NBA.com via Bleacher Report](https://bleacherreport.com/articles/2837639-og-warriors-are-rolling-but-dont-overlook-kevin-durants-value-in-nba-finals) |
| 2018-19 playoffs before Finals | Curry + Thompson + Green on, Durant off | net | 6 | 6.8 | +0.8 |  | [NBA.com via Bleacher Report](https://bleacherreport.com/articles/2837639-og-warriors-are-rolling-but-dont-overlook-kevin-durants-value-in-nba-finals) |
| 2018-19 playoffs | Green on | minutes | 850 | 850.5 | +0.5 |  | [NBA.com via The Ringer](https://www.theringer.com/2019/08/05/nba/draymond-green-extension-golden-state-warriors) |
| 2018-19 playoffs | Green on | ortg | 116.2 | 117.6 | +1.4 |  | [NBA.com via The Ringer](https://www.theringer.com/2019/08/05/nba/draymond-green-extension-golden-state-warriors) |
| 2018-19 playoffs | Green off | minutes | 216 | 215.5 | -0.5 |  | [NBA.com via The Ringer](https://www.theringer.com/2019/08/05/nba/draymond-green-extension-golden-state-warriors) |
| 2018-19 playoffs | Green off | ortg | 103.7 | 109.2 | +5.5 | **outside** | [NBA.com via The Ringer](https://www.theringer.com/2019/08/05/nba/draymond-green-extension-golden-state-warriors) |
| 2018-19 playoffs | Green off | drtg | 115.6 | 119.1 | +3.5 | **outside** | [NBA.com via The Ringer](https://www.theringer.com/2019/08/05/nba/draymond-green-extension-golden-state-warriors) |
| 2016-17 | Curry + Green on | minutes | 2044 | 2044.2 | +0.2 |  | [NBA.com via Medium](https://vince-2k.medium.com/durants-impact-metrics-don-t-show-everything-dc5a56cb6b7d) |
| 2016-17 | Curry + Green on | ortg | 119 | 121.1 | +2.1 | **outside** | [NBA.com via Medium](https://vince-2k.medium.com/durants-impact-metrics-don-t-show-everything-dc5a56cb6b7d) |
| 2016-17 | Curry + Green on | net | 17.7 | 17.7 | -0.0 |  | [NBA.com via Medium](https://vince-2k.medium.com/durants-impact-metrics-don-t-show-everything-dc5a56cb6b7d) |
| 2016-17 | Durant + Green on | minutes | 1249 | 1248.7 | -0.3 |  | [NBA.com via Medium](https://vince-2k.medium.com/durants-impact-metrics-don-t-show-everything-dc5a56cb6b7d) |
| 2016-17 | Durant + Green on | ortg | 119.1 | 122.1 | +3.0 | **outside** | [NBA.com via Medium](https://vince-2k.medium.com/durants-impact-metrics-don-t-show-everything-dc5a56cb6b7d) |
| 2016-17 | Durant + Green on | net | 18.8 | 18.9 | +0.1 |  | [NBA.com via Medium](https://vince-2k.medium.com/durants-impact-metrics-don-t-show-everything-dc5a56cb6b7d) |
| 2015-16 | Green on | plus_minus | 1070 | 1072.0 | +2.0 |  | [NBA box scores via StatMuse](https://www.statmuse.com/nba/ask/nba-leaders-in-plus-minus-each-year) |
| 2015-16 | Curry on | plus_minus | 1022 | 1022.0 | +0.0 |  | [NBA box scores via StatMuse](https://www.statmuse.com/nba/ask/steph-curry-career-plus-minus) |
| 2016-17 | Curry on | plus_minus | 1015 | 1015.0 | +0.0 |  | [NBA box scores via StatMuse](https://www.statmuse.com/nba/ask/steph-curry-career-plus-minus) |
| 2014-15 | Curry on | plus_minus | 920 | 920.0 | +0.0 |  | [NBA box scores via StatMuse](https://www.statmuse.com/nba/ask/steph-curry-career-plus-minus) |
| 2014-15 | Thompson on | plus_minus | 776 | 776.0 | +0.0 |  | [NBA box scores via StatMuse](https://www.statmuse.com/nba/ask/highest-estimated-plus-minus-by-season-nba) |
| 2016-17 | Durant on | plus_minus | 711 | 711.0 | +0.0 |  | [NBA box scores via StatMuse](https://www.statmuse.com/nba/ask/kevin-durant-on-off-ratings) |
| 2014-15 playoffs | Curry on | plus_minus | 163 | 166.0 | +3.0 |  | [NBA box scores via StatMuse](https://www.statmuse.com/nba/ask/steph-curry-playoff-plus-minus) |
| 2015-16 2016-04-01 | Thompson on | plus_minus | -8 | -8.0 | +0.0 |  | [Box score](https://www.statmuse.com/nba/ask/klay-thompson-2016-stat) |
| 2015-16 2016-03-30 | Thompson on | plus_minus | 10 | 10.0 | +0.0 |  | [Box score](https://www.statmuse.com/nba/ask/klay-thompson-2016-stat) |
| 2015-16 2016-03-27 | Thompson on | plus_minus | 13 | 13.0 | +0.0 |  | [Box score](https://www.statmuse.com/nba/ask/klay-thompson-2016-stat) |
| 2015-16 2016-03-19 | Thompson on | plus_minus | -6 | -6.0 | +0.0 |  | [Box score](https://www.statmuse.com/nba/ask/klay-thompson-2016-stat) |
| 2015-16 2016-03-18 | Thompson on | plus_minus | 2 | 2.0 | +0.0 |  | [Box score](https://www.statmuse.com/nba/ask/klay-thompson-2016-stat) |
| 2015-16 playoffs 2016-05-18 | Thompson on | plus_minus | 26 | 26.0 | +0.0 |  | [Box score](https://www.statmuse.com/nba/ask/klayt-2016-playoffs) |
| 2015-16 playoffs 2016-05-11 | Thompson on | plus_minus | 0 | 0.0 | +0.0 |  | [Box score](https://www.statmuse.com/nba/ask/klayt-2016-playoffs) |
| 2015-16 playoffs 2016-04-24 | Thompson on | plus_minus | 23 | 23.0 | +0.0 |  | [Box score](https://www.statmuse.com/nba/ask/klayt-2016-playoffs) |
| 2015-16 playoffs 2016-04-18 | Thompson on | plus_minus | 16 | 16.0 | +0.0 |  | [Box score](https://www.statmuse.com/nba/ask/klayt-2016-playoffs) |
| 2016-17 2017-03-18 | Thompson on | plus_minus | 11 | 11.0 | +0.0 |  | [Box score](https://www.statmuse.com/nba/ask/klay-thompson-stats-2017) |
| 2016-17 2017-03-16 | Thompson on | plus_minus | 19 | 19.0 | +0.0 |  | [Box score](https://www.statmuse.com/nba/ask/klay-thompson-stats-2017) |
| 2016-17 2017-03-10 | Thompson on | plus_minus | 9 | 9.0 | +0.0 |  | [Box score](https://www.statmuse.com/nba/ask/klay-thompson-stats-2017) |
| 2015-16 2016-01-31 | Thompson on | plus_minus | 24 | 24.0 | +0.0 |  | [Box score](https://www.basketball-reference.com/players/t/thompkl01/gamelog/2016/) |
| 2015-16 2016-02-03 | Thompson on | plus_minus | 16 | 16.0 | +0.0 |  | [Box score](https://www.basketball-reference.com/players/t/thompkl01/gamelog/2016/) |
| 2016-17 2017-02-28 | Thompson on | plus_minus | -17 | -17.0 | +0.0 |  | [Box score](https://www.basketball-reference.com/players/t/thompkl01/gamelog/2017/) |
| 2021-22 2022-01-31 | Thompson on | plus_minus | 7 | 7.0 | +0.0 |  | [Box score](https://www.basketball-reference.com/players/t/thompkl01/gamelog/2022/) |
