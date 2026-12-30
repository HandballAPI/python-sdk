# Handball API: Python client

The official Python client for the [Handball API](https://handballapi.com): handball results, fixtures, league tables, player and goalkeeper statistics, squads, head to head and team ratings, from national leagues down to the regions and the world championships, for men and women.

[Website](https://handballapi.com) · [Documentation](https://handballapi.com/documentation) · [Get a free key](https://handballapi.com/signup) · [Plans](https://handballapi.com/pricing) · [Support](https://handballapi.com/support)

```python
from handballapi import Client

handball = Client("your key")

for match in handball.results.yesterday().items():
    home, away = match["home"], match["away"]
    print(match["competition"]["name"], home["name"], home["goals"], away["goals"], away["name"])
```

That runs on the free key. On a day after no play the list is empty.

## Contents

- [What the data covers](#what-the-data-covers)
- [Install](#install)
- [Quick start](#quick-start)
- [What the free key opens](#what-the-free-key-opens)
- [Recipes](#recipes): [find a competition](#find-a-competition) · [a league table](#a-league-table) · [top scorers](#top-scorers-and-goalkeepers) · [a player's figures](#a-players-figures) · [player lines](#player-lines-of-a-match) · [a team's season](#a-teams-season) · [head to head](#head-to-head) · [fixtures](#fixtures) · [ratings](#ratings) · [home advantage](#home-advantage) · [keep a copy current](#keep-a-copy-current) · [pandas](#results-into-pandas)
- [Every endpoint](#every-endpoint)
- [Paging](#paging)
- [Async](#async)
- [Errors](#errors)
- [Limits and retries](#limits-and-retries)
- [Settings](#settings)
- [Questions](#questions)

## What the data covers

| | |
|---|---|
| **Results** | More than 197,000, with half-time scores, from 25 countries and groups |
| **Player lines** | More than 2.1 million: goals, shots, 7 metre throws, assists, cards, saves and shots faced |
| **Tables** | Overall, home and away, by stage or group, for any season held |
| **Leaders** | Scorers, assists, save rates, 7 metre takers and discipline |
| **Teams** | Squads, form, runs, season records and head to head |
| **Ratings** | Every active team against its country's average, after every match day |
| **Referees and halls** | Every match a referee took charge of, and every hall with its teams and crowds |
| **Fixtures** | Up to 14 days ahead, with postponed and cancelled matches marked |

Not every league is held, and not every match has player lines. The [coverage page](https://handballapi.com/coverage) lists what is, country by country, and `handball.database.completeness()` gives it season by season.

## Install

```bash
pip install git+https://github.com/HandballAPI/python-sdk
```

Python 3.9 or newer. The only dependency is [httpx](https://www.python-httpx.org).

## Quick start

1. Get a [free key](https://handballapi.com/signup). No card is needed.
2. Set it as `HANDBALL_API_KEY`, or pass it to `Client("your key")`.
3. Ask for something:

```python
from handballapi import Client

with Client() as handball:
    for match in handball.fixtures.list(14, country="dk").items():
        print(match["kickoff_local"], match["competition"]["name"], match["home"]["name"], "v", match["away"]["name"])
```

An answer behaves like the data inside it, and also tells you about the call:

```python
team = handball.teams.get("tm_ej6098fb")
team["name"]                                # "Zagreb"
team.data                                   # the plain dict
team.meta                                   # paging, and notes on the answer
team.rate_limit.quota_remaining             # calls left, when the API says
```

There are more ready-to-run scripts in [`examples/`](examples).

## What the free key opens

The calls marked **Free** in [the table below](#every-endpoint), at 50 calls a day and 10 a minute. Results on it are those of yesterday and today. Competitions, teams, players and fixtures are open too.

A call your plan does not reach raises `UpgradeRequiredError`, and `plan_needed` names the plan that opens it.

## Recipes

### Find a competition

```python
for x in handball.competitions.list(country="dk", gender="women").items():
    print(x["id"], x["name"], x["kind"], x["seasons"], "seasons")

for season in handball.competitions.seasons("cp_xnsh47qz"):
    print(season["season"], season["matches"], season["teams"])
```

### A league table

```python
for row in handball.competitions.table("cp_xnsh47qz", "2025/26"):
    print(row["rank"], row["name"], row["played"], row["won"], row["drawn"], row["lost"], row["goal_diff"], row["points"])

handball.competitions.table("cp_xnsh47qz", "2025/26", group="A")    # one group of it
handball.competitions.home_away("cp_xnsh47qz", "2025/26")["home"]   # home matches only
```

### Top scorers and goalkeepers

```python
for row in handball.competitions.scorers("cp_xnsh47qz", "2025/26", limit=10):
    print(row["rank"], row["name"], row["team"], row["goals"], row["goals_per_match"])

for row in handball.competitions.goalkeepers("cp_xnsh47qz", "2025/26", min_shots=200, limit=10):
    print(row["name"], row["saves"], "of", row["shots_faced"], row["save_rate"])
```

### A player's figures

```python
player = handball.players.list("bruno levak")[0]
career = handball.players.career(player["player_id"])["totals"]
print(player["name"], career["matches"], "matches", career["goals"], "goals", career["assists"], "assists")

for m in handball.players.matches(player["player_id"]).items(max=10):
    print(m["date_utc"][:10], m["home"]["name"], "v", m["away"]["name"], m["line"]["goals"], "goals from", m["line"]["shots"], "shots")
```

### Player lines of a match

```python
for x in handball.matches.players("mt_h5h9qxrp", "home"):
    print(x["shirt"], x["name"], x["goals"], x["shots"], x["two_min"])
```

### A team's season

```python
for x in handball.teams.stats("tm_ej6098fb", "2025/26"):
    print(x["competition"]["name"], x["won"], x["drawn"], x["lost"], x["goals_for_per_match"], x["form"])

runs = handball.teams.streaks("tm_ej6098fb")
print("longest winning run", runs["longest_winning_run"], "unbeaten", runs["longest_unbeaten_run"])
```

### Head to head

```python
meetings = handball.teams.head_to_head("tm_ej6098fb", "tm_46mxfsed")
print(meetings.meta["summary"])                                 # from the first team's side
for m in meetings.items(max=5):
    print(m["date_utc"][:10], m["home"]["name"], m["home"]["goals"], m["away"]["goals"], m["away"]["name"])
```

### Fixtures

```python
for m in handball.teams.fixtures("tm_ej6098fb"):
    print(m["date_utc"], m["home"]["name"], "v", m["away"]["name"], m["status"])

for r in handball.competitions.rounds("cp_xnsh47qz"):
    print(r["group"], r["round"], r["played"], "of", r["matches"], "played")
```

### Ratings

A rating is how many goals better a team is than the average team of its country.

```python
for row in handball.ratings.list("no", "women", per_page=10):
    print(row["rank"], row["name"], row["rating"], row["change_30d"])

history = handball.teams.rating("tm_ej6098fb")["history"]
```

### Home advantage

```python
for row in handball.stats.home_advantage("no").items(max=10):
    print(row)
```

### Keep a copy current

```python
from datetime import datetime, timedelta, timezone

an_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
for page in handball.database.updates(an_hour_ago).pages():
    for m in page:
        print(m["changed_at"], m["id"], m["status"])
since = page.meta["next_since"]                                 # ask again from here
```

Each page says how far it goes, so the time to ask from next is the one on the last page.

### Results into pandas

```python
import pandas as pd

df = pd.json_normalize(list(handball.competitions.results("cp_xnsh47qz", "2025/26", per_page=200).items()))
df["goals"] = df["home.goals"] + df["away.goals"]
df["goals"].describe()
```

## Every endpoint

The 65 endpoints here each link to their own page in the documentation, with every parameter. The last column is the smallest plan that opens a call. The plan also sets how far back results reach: Results reads this season and the last, and Archive everything held.

### Results

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `results.yesterday()` | [`GET /v1/results/yesterday`](https://handballapi.com/documentation/results-yesterday) | Every match finished yesterday, in UTC, newest first | Free |
| `results.today()` | [`GET /v1/results/today`](https://handballapi.com/documentation/results-today) | Every match finished so far today, in UTC | Free |
| `results.latest()` | [`GET /v1/results/latest`](https://handballapi.com/documentation/results-latest) | Matches finished in the last days, up to 7 | Free |
| `results.list()` | [`GET /v1/results`](https://handballapi.com/documentation/results-by-date) | Every match finished on a day | Free |
| `results.between()` | [`GET /v1/results/range`](https://handballapi.com/documentation/results-range) | Every match finished between two days, up to 32 days apart | Free |

### Fixtures

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `fixtures.list()` | [`GET /v1/fixtures`](https://handballapi.com/documentation/fixtures) | Matches of the next days, up to 14, soonest first | Free |
| `fixtures.today()` | [`GET /v1/fixtures/today`](https://handballapi.com/documentation/fixtures-today) | Matches still to be played today, in UTC | Free |
| `fixtures.tomorrow()` | [`GET /v1/fixtures/tomorrow`](https://handballapi.com/documentation/fixtures-tomorrow) | Every match set for tomorrow, in UTC | Free |

### Matches

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `matches.list()` | [`GET /v1/matches`](https://handballapi.com/documentation/matches-search) | Matches by team, competition, season, dates and status | Results |
| `matches.get()` | [`GET /v1/matches/{id}`](https://handballapi.com/documentation/match) | One match: score, half-time, venue, crowd, referees and shootout | Free |
| `matches.players()` | [`GET /v1/matches/{id}/players`](https://handballapi.com/documentation/match-players) | A line for each player: goals, shots, 7 metre throws, assists, cards and saves | Results |
| `matches.officials()` | [`GET /v1/matches/{id}/officials`](https://handballapi.com/documentation/match-officials) | The referees of a match | Free |

### Competitions

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `competitions.list()` | [`GET /v1/competitions`](https://handballapi.com/documentation/competitions) | Competitions by name, country, and men or women | Free |
| `competitions.get()` | [`GET /v1/competitions/{id}`](https://handballapi.com/documentation/competition) | One competition: country, kind, seasons held and the latest one | Free |
| `competitions.seasons()` | [`GET /v1/competitions/{id}/seasons`](https://handballapi.com/documentation/competition-seasons) | Every season of a competition, newest first | Free |
| `competitions.results()` | [`GET /v1/competitions/{id}/results`](https://handballapi.com/documentation/competition-results) | Every result of a season, by stage, group or round | Free |
| `competitions.fixtures()` | [`GET /v1/competitions/{id}/fixtures`](https://handballapi.com/documentation/competition-fixtures) | The matches still to be played, soonest first | Free |
| `competitions.rounds()` | [`GET /v1/competitions/{id}/rounds`](https://handballapi.com/documentation/competition-rounds) | The rounds, groups and stages of a season, with how many matches are played | Free |
| `competitions.teams()` | [`GET /v1/competitions/{id}/teams`](https://handballapi.com/documentation/competition-teams) | Every team of a season | Free |
| `competitions.table()` | [`GET /v1/competitions/{id}/table`](https://handballapi.com/documentation/competition-table) | The league table, or one `stage` or `group` of it | Results |
| `competitions.home_away()` | [`GET /v1/competitions/{id}/home-away`](https://handballapi.com/documentation/competition-home-away) | Two tables: home matches only and away matches only | Results |
| `competitions.form()` | [`GET /v1/competitions/{id}/form`](https://handballapi.com/documentation/competition-form) | Every team with its last five results and current run | Results |
| `competitions.stats()` | [`GET /v1/competitions/{id}/stats`](https://handballapi.com/documentation/competition-stats) | A season in figures: goals a match, home wins, draws and crowds | Results |
| `competitions.records()` | [`GET /v1/competitions/{id}/records`](https://handballapi.com/documentation/competition-records) | The biggest win, the most and fewest goals, and the largest crowd | Results |
| `competitions.attendance()` | [`GET /v1/competitions/{id}/attendance`](https://handballapi.com/documentation/competition-attendance) | Home crowds by team, where they are published | Results |
| `competitions.scorers()` | [`GET /v1/competitions/{id}/scorers`](https://handballapi.com/documentation/competition-scorers) | The leading scorers | Results |
| `competitions.assists()` | [`GET /v1/competitions/{id}/assists`](https://handballapi.com/documentation/competition-assists) | The leading assist makers, where assists are published | Results |
| `competitions.goalkeepers()` | [`GET /v1/competitions/{id}/goalkeepers`](https://handballapi.com/documentation/competition-goalkeepers) | The best save rates, among goalkeepers who faced `min_shots` | Results |
| `competitions.seven_metres()` | [`GET /v1/competitions/{id}/seven-metres`](https://handballapi.com/documentation/competition-seven-metres) | The leading 7 metre takers, with the rate scored | Results |
| `competitions.discipline()` | [`GET /v1/competitions/{id}/discipline`](https://handballapi.com/documentation/competition-discipline) | The most red cards, suspensions and yellow cards | Results |

### Teams

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `teams.list()` | [`GET /v1/teams`](https://handballapi.com/documentation/teams) | Teams by name or country | Free |
| `teams.get()` | [`GET /v1/teams/{id}`](https://handballapi.com/documentation/team) | One team and the competitions it has played in | Free |
| `teams.results()` | [`GET /v1/teams/{id}/results`](https://handballapi.com/documentation/team-results) | Every result of a team, newest first | Free |
| `teams.fixtures()` | [`GET /v1/teams/{id}/fixtures`](https://handballapi.com/documentation/team-fixtures) | A team's matches ahead, soonest first | Free |
| `teams.squad()` | [`GET /v1/teams/{id}/squad`](https://handballapi.com/documentation/team-squad) | The players of a season, with matches and goals | Results |
| `teams.scorers()` | [`GET /v1/teams/{id}/scorers`](https://handballapi.com/documentation/team-scorers) | A team's leading scorers in a season | Results |
| `teams.stats()` | [`GET /v1/teams/{id}/stats`](https://handballapi.com/documentation/team-stats) | A team's season: record, home and away, goals a match and form | Results |
| `teams.seasons()` | [`GET /v1/teams/{id}/seasons`](https://handballapi.com/documentation/team-seasons) | A team's record season by season, newest first | Results |
| `teams.form()` | [`GET /v1/teams/{id}/form`](https://handballapi.com/documentation/team-form) | A team's last results, each marked won, drawn or lost | Results |
| `teams.streaks()` | [`GET /v1/teams/{id}/streaks`](https://handballapi.com/documentation/team-streaks) | A team's current run, and its longest winning, unbeaten and losing runs | Results |
| `teams.head_to_head()` | [`GET /v1/teams/{id}/head-to-head`](https://handballapi.com/documentation/head-to-head) | Every match between two teams, with the record in `meta["summary"]` | Results |
| `teams.rating()` | [`GET /v1/teams/{id}/rating`](https://handballapi.com/documentation/team-rating) | A team's rating, its place in its country, and the rating after every match day | Results |

### Players and goalkeepers

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `players.list()` | [`GET /v1/players`](https://handballapi.com/documentation/players-search) | Players by at least 3 letters of a name | Free |
| `players.get()` | [`GET /v1/players/{id}`](https://handballapi.com/documentation/player) | One player: latest team, position, birth date where published, matches and goals | Free |
| `players.matches()` | [`GET /v1/players/{id}/matches`](https://handballapi.com/documentation/player-matches) | Every match of a player, newest first, with the figures in each | Results |
| `players.seasons()` | [`GET /v1/players/{id}/seasons`](https://handballapi.com/documentation/player-seasons) | A player's seasons by competition and team | Results |
| `players.career()` | [`GET /v1/players/{id}/career`](https://handballapi.com/documentation/player-career) | Career totals, whole and by competition | Results |
| `players.leaders()` | [`GET /v1/players/leaders`](https://handballapi.com/documentation/players-leaders) | The leading players in `goals`, `seven_m_goals`, `assists` or `two_min`, by season, country or position | Results |
| `players.goalkeepers()` | [`GET /v1/goalkeepers/leaders`](https://handballapi.com/documentation/goalkeepers-leaders) | The best save rates over every competition, a season or a country | Results |

### Referees

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `referees.list()` | [`GET /v1/referees`](https://handballapi.com/documentation/referees) | Referees by name or country | Free |
| `referees.get()` | [`GET /v1/referees/{id}`](https://handballapi.com/documentation/referee) | One referee: countries, and matches held | Free |
| `referees.matches()` | [`GET /v1/referees/{id}/matches`](https://handballapi.com/documentation/referee-matches) | Every result a referee took charge of, newest first | Results |
| `referees.stats()` | [`GET /v1/referees/{id}/stats`](https://handballapi.com/documentation/referee-stats) | A referee's home win rate, goals, suspensions and 7 metre throws a match | Results |

### Venues

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `venues.list()` | [`GET /v1/venues`](https://handballapi.com/documentation/venues) | Halls by name or country | Free |
| `venues.get()` | [`GET /v1/venues/{id}`](https://handballapi.com/documentation/venue) | One hall: its home teams and crowds | Results |
| `venues.matches()` | [`GET /v1/venues/{id}/matches`](https://handballapi.com/documentation/venue-matches) | Every result played at a hall, newest first | Results |

### Countries

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `countries.list()` | [`GET /v1/countries`](https://handballapi.com/documentation/countries) | Every country and group held, with its matches and dates | Free |
| `countries.competitions()` | [`GET /v1/countries/{code}/competitions`](https://handballapi.com/documentation/country-competitions) | Every competition of a country, the busiest first | Free |

### Ratings

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `ratings.list()` | [`GET /v1/ratings`](https://handballapi.com/documentation/ratings) | The teams of a country by rating: goals better than its average team | Results |

### Statistics

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `stats.home_advantage()` | [`GET /v1/stats/home-advantage`](https://handballapi.com/documentation/stats-home-advantage) | Home wins, draws, away wins and goals, by country and season | Results |
| `stats.half_time()` | [`GET /v1/stats/half-time-full-time`](https://handballapi.com/documentation/stats-half-time-full-time) | How often each half-time lead held, with the comebacks | Results |

### What is held and what changed

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `database.completeness()` | [`GET /v1/meta/completeness`](https://handballapi.com/documentation/meta-completeness) | How complete each competition season is, field by field | Free |
| `database.seasons()` | [`GET /v1/meta/seasons`](https://handballapi.com/documentation/meta-seasons) | Every season held, newest first, with its countries | Free |
| `database.updates()` | [`GET /v1/updates`](https://handballapi.com/documentation/updates) | Matches added or changed since a time, up to 7 days back, oldest change first | Results |

### Your key

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `account.usage()` | [`GET /v1/usage`](https://handballapi.com/documentation/usage) | The plan, calls used, the limits and how far back results reach | Free |

## Paging

Lists come 100 rows a page, or up to 200 with `per_page`. `items()` walks all of them, fetching as it goes:

```python
for m in handball.teams.results("tm_ej6098fb").items():          # every result
    ...
for m in handball.teams.results("tm_ej6098fb").items(max=20):  # the last 20
    ...
for page in handball.players.matches("pl_4z90kfn7").pages():
    print(page.meta["count"])
```

Each page is one call.

## Async

`AsyncClient` has the same resources and calls:

```python
import asyncio
from handballapi import AsyncClient

async def main():
    async with AsyncClient() as handball:
        a, b = await asyncio.gather(handball.teams.get("tm_ej6098fb"), handball.teams.get("tm_46mxfsed"))
        print(a["name"], b["name"])
        page = await handball.results.yesterday()
        async for m in page.items():
            print(m["home"]["name"], m["home"]["goals"], m["away"]["goals"], m["away"]["name"])

asyncio.run(main())
```

## Errors

Every error extends `HandballAPIError`. Those the API sends also carry `status`, `code` and `docs`, a link that explains it.

| Exception | When |
|---|---|
| `AuthenticationError` | No key, or one the API does not know |
| `UpgradeRequiredError` | The endpoint or the dates are on a bigger plan, which `plan_needed` names |
| `NotFoundError` | Nothing has that id, or no results are held for what was asked |
| `ValidationError` | A parameter is missing, malformed or unknown; the message names it |
| `RateLimitError` | Too many calls this minute, and the retries ran out |
| `QuotaExceededError` | The day's calls are spent. They start again at 00:00 UTC |
| `ServerError` | Something went wrong on the API's side |
| `ConnectionError` | No answer came back |

```python
from handballapi import NotFoundError, UpgradeRequiredError

try:
    match = handball.matches.get("mt_h5h9qxrp")
except NotFoundError:
    print("No such match")
except UpgradeRequiredError as e:
    print(e, e.plan_needed)
```

The API's own list is on the [errors page](https://handballapi.com/documentation/errors).

## Limits and retries

- Over the minute's limit, the client waits as long as the API asks, then tries again.
- Server errors and lost connections are tried twice more, with a growing wait.
- A spent quota, a bad request or a missing plan is raised at once.
- `handball.last_rate_limit` holds the limits from the last answer, and `handball.account.usage()` reads them in full without counting as a call.

The limits for each plan are on the [plans page](https://handballapi.com/pricing).

## Settings

```python
Client(
    api_key=None,          # or HANDBALL_API_KEY
    timeout=30.0,          # seconds for one call
    max_retries=2,
    max_retry_delay=60.0,  # a longer wait is raised instead
    http_client=None,      # your own httpx.Client, for a proxy
)
```

Any path can also be asked for directly: `handball.get("/v1/teams/{id}/seasons", {"id": "tm_ej6098fb"})`.

## Questions

**Is there a free handball API?** Yes. A [free key](https://handballapi.com/signup) reads results from yesterday and today, fixtures ahead, and every competition, team and player, with no card.

**Does it have live handball scores?** No. Results are in after the final whistle.

**Which countries does it cover?** 25 countries and groups, among them Norway, Denmark, Sweden, Germany, Spain, Croatia, Slovenia and Serbia, with the world championships. `handball.countries.list()` has them all.

**Does it cover women's handball?** Yes, everywhere. Pass `gender="women"`.

**How far back does it go?** It differs by league. `handball.competitions.seasons(id)` lists the seasons of each.

**Can an AI assistant use it?** Yes. The API has its own [MCP server](https://handballapi.com/mcp) for Claude and other assistants.

**Something is wrong or missing.** For the data or your account, use the [support page](https://handballapi.com/support). For this client, open an [issue](https://github.com/HandballAPI/python-sdk/issues).

## Licence

The code is MIT licensed, see [LICENSE](LICENSE). The data is under the [API's terms](https://handballapi.com/terms).
