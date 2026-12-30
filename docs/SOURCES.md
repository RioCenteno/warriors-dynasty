# Sources

Add a row whenever something new is used.

## Data in the pipeline

| Source | What we use | Seasons | Got it | Terms |
|---|---|---|---|---|
| [shufinskiy/nba_data](https://github.com/shufinskiy/nba_data), `nbastats` files | NBA.com play-by-play: the base for lineups, points and possessions | 2014-15 to 2021-22, regular season and playoffs | 2026-12-29 | Repo is Apache 2.0; the underlying stats come from the NBA |
| Same repo, `shotdetail` files | Shot locations, game dates, team codes | Same | 2026-12-29 | Same |
| Same repo, `pbpstats` files | Possession counts, used only as a cross-check | Same | 2026-12-29 | Same; compiled from pbpstats.com |

Exact files, URLs, sizes and SHA-256 checksums: `data/manifest.csv`.

## Published numbers we check against

In `data/reference/`, with a URL on every row. Read by hand from web search previews and articles, not scraped.
The live pages were not opened: Basketball-Reference blocks automated access, and the NBA.com page did not show its table.

| Source | Used for |
|---|---|
| NBA.com on/off page and player page | 2017-18 on/off for the core four; Green's ratings 2014-15 to 2016-17 |
| Basketball-Reference on/off pages | Curry in five seasons, Durant 2017-18, Thompson 2022 playoffs |
| 82games | Thompson and Durant, 2017-18 |
| StatMuse and Basketball-Reference game logs | Plus-minus, by season and by game |
| Basketball-Reference on/off pages, StatMuse | Team eFG% on/off and season shooting lines (`published_shooting.csv`) |
| Bleacher Report, The Ringer, a Medium post by vince-2k | NBA.com figures they quote for combinations and the 2019 playoffs |
| [Wikipedia, list of Warriors seasons](https://en.wikipedia.org/wiki/List_of_Golden_State_Warriors_seasons) | Win-loss records |

## Code

All pipeline code was written for this project by Claude. Built with Python 3.13.18, duckdb 2.0.1, pandas 3.0.5,
numpy 2.5.3, pyarrow 27.0.0, scipy 1.18.1, pytest 9.1.1.

## Considered, not used

| Source | Why |
|---|---|
| [nba_api](https://github.com/swar/nba_api) | Needs NBA.com, which was blocked where this was built. Would add how open each shot was. |
| Scraping Basketball-Reference | Blocks automated access |
