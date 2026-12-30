"""Every endpoint, grouped as resources. Each is written once and serves both clients: on
:class:`~handballapi.Client` a call returns a :class:`~handballapi.Response`, on
:class:`~handballapi.AsyncClient` an awaitable :class:`~handballapi.AsyncResponse`.

Each description ends with the smallest plan that opens it: https://handballapi.com/pricing

Ids start with what they name: ``mt_`` a match, ``cp_`` a competition, ``tm_`` a team, ``pl_`` a player, ``rf_`` a referee
and ``vn_`` a venue. ``country`` is a short code, such as ``dk``, or ``ihf`` for the world championships. ``season`` is
written as ``2025/26``, and is the latest one with results when left out. A page holds up to 200 rows.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Generic, Mapping, Optional, Sequence, TypeVar, Union

R = TypeVar("R")

Day = Union[str, date]
"""``YYYY-MM-DD``, or a date."""


class _Resource(Generic[R]):
    def __init__(self, client: Any) -> None:
        self._c = client

    def _get(self, path: str, /, **params: Any) -> R:
        # "from" is a word Python keeps for itself, so the methods say date_from and date_to.
        named = {{"date_from": "from", "date_to": "to"}.get(k, k): v for k, v in params.items()}
        return self._c.get(path, named)  # type: ignore[no-any-return]


class Results(_Resource[R]):
    """Results day by day."""

    def yesterday(self, country: Optional[str] = None, *, per_page: Optional[int] = None, page: Optional[int] = None,
                  cursor: Optional[str] = None) -> R:
        """``GET /v1/results/yesterday``: every match finished yesterday, in UTC, newest first. Plan: Free."""
        return self._get("/v1/results/yesterday", country=country, per_page=per_page, page=page, cursor=cursor)

    def today(self, country: Optional[str] = None, *, per_page: Optional[int] = None, page: Optional[int] = None,
              cursor: Optional[str] = None) -> R:
        """``GET /v1/results/today``: every match finished so far today, in UTC. Plan: Free."""
        return self._get("/v1/results/today", country=country, per_page=per_page, page=page, cursor=cursor)

    def latest(self, days: Optional[int] = None, *, country: Optional[str] = None, per_page: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/results/latest``: matches finished in the last days, up to 7. Plan: Free."""
        return self._get("/v1/results/latest", days=days, country=country, per_page=per_page, page=page,
                         cursor=cursor)

    def list(self, date: Day, *, country: Optional[str] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/results``: every match finished on a day. The free key reads yesterday and today. Plan:
        Free."""
        return self._get("/v1/results", date=date, country=country, per_page=per_page, page=page, cursor=cursor)

    def between(self, date_from: Day, date_to: Day, *, country: Optional[str] = None, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/results/range``: every match finished between two days, up to 32 days apart. Plan:
        Free."""
        return self._get("/v1/results/range", date_from=date_from, date_to=date_to, country=country,
                         per_page=per_page, page=page, cursor=cursor)


class Fixtures(_Resource[R]):
    """Matches ahead."""

    def list(self, days: Optional[int] = None, *, country: Optional[str] = None, status: Optional[str] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/fixtures``: matches of the next days, up to 14, soonest first. ``status`` is
        ``scheduled``, ``postponed`` or ``cancelled``. Plan: Free."""
        return self._get("/v1/fixtures", days=days, country=country, status=status, per_page=per_page, page=page,
                         cursor=cursor)

    def today(self, country: Optional[str] = None, *, status: Optional[str] = None, per_page: Optional[int] = None,
              page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/fixtures/today``: matches still to be played today, in UTC. Plan: Free."""
        return self._get("/v1/fixtures/today", country=country, status=status, per_page=per_page, page=page,
                         cursor=cursor)

    def tomorrow(self, country: Optional[str] = None, *, status: Optional[str] = None, per_page: Optional[int] = None,
                 page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/fixtures/tomorrow``: every match set for tomorrow, in UTC. Plan: Free."""
        return self._get("/v1/fixtures/tomorrow", country=country, status=status, per_page=per_page, page=page,
                         cursor=cursor)


class Matches(_Resource[R]):
    """One match, or matches found by team, competition and season."""

    def list(self, team: Optional[str] = None, competition: Optional[str] = None, *, season: Optional[str] = None,
             date_from: Optional[Day] = None, date_to: Optional[Day] = None, status: Optional[str] = None,
             country: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/matches``: matches by team, competition, season, dates and status. Plan: Results."""
        return self._get("/v1/matches", team=team, competition=competition, season=season, date_from=date_from,
                         date_to=date_to, status=status, country=country, per_page=per_page, page=page, cursor=cursor)

    def get(self, match_id: str) -> R:  # noqa: A002
        """``GET /v1/matches/{id}``: one match: score, half-time, venue, crowd, referees and shootout. Plan:
        Free."""
        return self._get("/v1/matches/{id}", id=match_id)

    def players(self, match_id: str, team: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/matches/{id}/players``: a line for each player: goals, shots, 7 metre throws, assists,
        cards and saves. ``team`` is ``home`` or ``away``. Plan: Results."""
        return self._get("/v1/matches/{id}/players", id=match_id, team=team)

    def officials(self, match_id: str) -> R:  # noqa: A002
        """``GET /v1/matches/{id}/officials``: the referees of a match. Plan: Free."""
        return self._get("/v1/matches/{id}/officials", id=match_id)


class Competitions(_Resource[R]):
    """Leagues and cups: tables, results and season leaders."""

    def list(self, q: Optional[str] = None, *, country: Optional[str] = None, gender: Optional[str] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/competitions``: competitions by name, country, and men or women. Plan: Free."""
        return self._get("/v1/competitions", q=q, country=country, gender=gender, per_page=per_page, page=page,
                         cursor=cursor)

    def get(self, competition_id: str) -> R:  # noqa: A002
        """``GET /v1/competitions/{id}``: one competition: country, kind, seasons held and the latest one.
        Plan: Free."""
        return self._get("/v1/competitions/{id}", id=competition_id)

    def seasons(self, competition_id: str) -> R:  # noqa: A002
        """``GET /v1/competitions/{id}/seasons``: every season of a competition, newest first. Plan: Free."""
        return self._get("/v1/competitions/{id}/seasons", id=competition_id)

    def results(self, competition_id: str, season: Optional[str] = None, *, stage: Optional[str] = None,
                group: Optional[str] = None, round: Optional[int] = None, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/competitions/{id}/results``: every result of a season, by stage, group or round. Plan:
        Free."""
        return self._get("/v1/competitions/{id}/results", id=competition_id, season=season, stage=stage, group=group,
                         round=round, per_page=per_page, page=page, cursor=cursor)

    def fixtures(self, competition_id: str, *, status: Optional[str] = None, stage: Optional[str] = None,
                 group: Optional[str] = None, round: Optional[int] = None, per_page: Optional[int] = None,
                 page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/competitions/{id}/fixtures``: the matches still to be played, soonest first. Plan:
        Free."""
        return self._get("/v1/competitions/{id}/fixtures", id=competition_id, status=status, stage=stage, group=group,
                         round=round, per_page=per_page, page=page, cursor=cursor)

    def rounds(self, competition_id: str, season: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/competitions/{id}/rounds``: the rounds, groups and stages of a season, with how many
        matches are played. Plan: Free."""
        return self._get("/v1/competitions/{id}/rounds", id=competition_id, season=season)

    def teams(self, competition_id: str, season: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/competitions/{id}/teams``: every team of a season. Plan: Free."""
        return self._get("/v1/competitions/{id}/teams", id=competition_id, season=season)

    def table(self, competition_id: str, season: Optional[str] = None, *, stage: Optional[str] = None,  # noqa: A002
              group: Optional[str] = None) -> R:
        """``GET /v1/competitions/{id}/table``: the league table, or one ``stage`` or ``group`` of it. Plan:
        Results."""
        return self._get("/v1/competitions/{id}/table", id=competition_id, season=season, stage=stage, group=group)

    def home_away(self, competition_id: str, season: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/competitions/{id}/home-away``: two tables: home matches only and away matches only. Plan:
        Results."""
        return self._get("/v1/competitions/{id}/home-away", id=competition_id, season=season)

    def form(self, competition_id: str, season: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/competitions/{id}/form``: every team with its last five results and current run. Plan:
        Results."""
        return self._get("/v1/competitions/{id}/form", id=competition_id, season=season)

    def stats(self, competition_id: str, season: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/competitions/{id}/stats``: a season in figures: goals a match, home wins, draws and
        crowds. Plan: Results."""
        return self._get("/v1/competitions/{id}/stats", id=competition_id, season=season)

    def records(self, competition_id: str, season: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/competitions/{id}/records``: the biggest win, the most and fewest goals, and the largest
        crowd. Plan: Results."""
        return self._get("/v1/competitions/{id}/records", id=competition_id, season=season)

    def attendance(self, competition_id: str, season: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/competitions/{id}/attendance``: home crowds by team, where they are published. Plan:
        Results."""
        return self._get("/v1/competitions/{id}/attendance", id=competition_id, season=season)

    def scorers(self, competition_id: str, season: Optional[str] = None, *, limit: Optional[int] = None) -> R:
        """``GET /v1/competitions/{id}/scorers``: the leading scorers. Plan: Results."""
        return self._get("/v1/competitions/{id}/scorers", id=competition_id, season=season, limit=limit)

    def assists(self, competition_id: str, season: Optional[str] = None, *, limit: Optional[int] = None) -> R:
        """``GET /v1/competitions/{id}/assists``: the leading assist makers, where assists are published.
        Plan: Results."""
        return self._get("/v1/competitions/{id}/assists", id=competition_id, season=season, limit=limit)

    def goalkeepers(self, competition_id: str, season: Optional[str] = None, *, min_shots: Optional[int] = None,
                    limit: Optional[int] = None) -> R:
        """``GET /v1/competitions/{id}/goalkeepers``: the best save rates, among goalkeepers who faced
        ``min_shots``. Plan: Results."""
        return self._get("/v1/competitions/{id}/goalkeepers", id=competition_id, season=season, min_shots=min_shots,
                         limit=limit)

    def seven_metres(self, competition_id: str, season: Optional[str] = None, *, limit: Optional[int] = None) -> R:
        """``GET /v1/competitions/{id}/seven-metres``: the leading 7 metre takers, with the rate scored. Plan:
        Results."""
        return self._get("/v1/competitions/{id}/seven-metres", id=competition_id, season=season, limit=limit)

    def discipline(self, competition_id: str, season: Optional[str] = None, *, limit: Optional[int] = None) -> R:
        """``GET /v1/competitions/{id}/discipline``: the most red cards, suspensions and yellow cards. Plan:
        Results."""
        return self._get("/v1/competitions/{id}/discipline", id=competition_id, season=season, limit=limit)


class Teams(_Resource[R]):
    """Teams: results, squads, form and head to head."""

    def list(self, q: Optional[str] = None, *, country: Optional[str] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/teams``: teams by name or country. Plan: Free."""
        return self._get("/v1/teams", q=q, country=country, per_page=per_page, page=page, cursor=cursor)

    def get(self, team_id: str) -> R:  # noqa: A002
        """``GET /v1/teams/{id}``: one team and the competitions it has played in. Plan: Free."""
        return self._get("/v1/teams/{id}", id=team_id)

    def results(self, team_id: str, season: Optional[str] = None, *, per_page: Optional[int] = None,  # noqa: A002
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/teams/{id}/results``: every result of a team, newest first. Plan: Free."""
        return self._get("/v1/teams/{id}/results", id=team_id, season=season, per_page=per_page, page=page,
                         cursor=cursor)

    def fixtures(self, team_id: str, *, status: Optional[str] = None, per_page: Optional[int] = None,  # noqa: A002
                 page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/teams/{id}/fixtures``: a team's matches ahead, soonest first. Plan: Free."""
        return self._get("/v1/teams/{id}/fixtures", id=team_id, status=status, per_page=per_page, page=page,
                         cursor=cursor)

    def squad(self, team_id: str, season: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/teams/{id}/squad``: the players of a season, with matches and goals. Plan: Results."""
        return self._get("/v1/teams/{id}/squad", id=team_id, season=season)

    def scorers(self, team_id: str, season: Optional[str] = None, *, limit: Optional[int] = None) -> R:  # noqa: A002
        """``GET /v1/teams/{id}/scorers``: a team's leading scorers in a season. Plan: Results."""
        return self._get("/v1/teams/{id}/scorers", id=team_id, season=season, limit=limit)

    def stats(self, team_id: str, season: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/teams/{id}/stats``: a team's season: record, home and away, goals a match and form. Plan:
        Results."""
        return self._get("/v1/teams/{id}/stats", id=team_id, season=season)

    def seasons(self, team_id: str) -> R:  # noqa: A002
        """``GET /v1/teams/{id}/seasons``: a team's record season by season, newest first. Plan: Results."""
        return self._get("/v1/teams/{id}/seasons", id=team_id)

    def form(self, team_id: str, last: Optional[int] = None) -> R:  # noqa: A002
        """``GET /v1/teams/{id}/form``: a team's last results, each marked won, drawn or lost. Plan:
        Results."""
        return self._get("/v1/teams/{id}/form", id=team_id, last=last)

    def streaks(self, team_id: str) -> R:  # noqa: A002
        """``GET /v1/teams/{id}/streaks``: a team's current run, and its longest winning, unbeaten and losing
        runs. Plan: Results."""
        return self._get("/v1/teams/{id}/streaks", id=team_id)

    def head_to_head(self, team_id: str, opponent_id: str, *, per_page: Optional[int] = None,  # noqa: A002
                     page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/teams/{id}/head-to-head``: every match between two teams, with the record in
        ``meta["summary"]``. Plan: Results."""
        return self._get("/v1/teams/{id}/head-to-head", id=team_id, opponent=opponent_id, per_page=per_page,
                         page=page, cursor=cursor)

    def rating(self, team_id: str) -> R:  # noqa: A002
        """``GET /v1/teams/{id}/rating``: a team's rating, its place in its country, and the rating after
        every match day. Plan: Results."""
        return self._get("/v1/teams/{id}/rating", id=team_id)


class Players(_Resource[R]):
    """Players and goalkeepers."""

    def list(self, q: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/players``: players by at least 3 letters of a name. Plan: Free."""
        return self._get("/v1/players", q=q, per_page=per_page, page=page, cursor=cursor)

    def get(self, player_id: str) -> R:  # noqa: A002
        """``GET /v1/players/{id}``: one player: latest team, position, birth date where published, matches
        and goals. Plan: Free."""
        return self._get("/v1/players/{id}", id=player_id)

    def matches(self, player_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,  # noqa: A002
                cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{id}/matches``: every match of a player, newest first, with the figures in each.
        Plan: Results."""
        return self._get("/v1/players/{id}/matches", id=player_id, per_page=per_page, page=page, cursor=cursor)

    def seasons(self, player_id: str) -> R:  # noqa: A002
        """``GET /v1/players/{id}/seasons``: a player's seasons by competition and team. Plan: Results."""
        return self._get("/v1/players/{id}/seasons", id=player_id)

    def career(self, player_id: str) -> R:  # noqa: A002
        """``GET /v1/players/{id}/career``: career totals, whole and by competition. Plan: Results."""
        return self._get("/v1/players/{id}/career", id=player_id)

    def leaders(self, stat: Optional[str] = None, *, season: Optional[str] = None, country: Optional[str] = None,
                gender: Optional[str] = None, competition: Optional[str] = None, position: Optional[str] = None,
                limit: Optional[int] = None) -> R:
        """``GET /v1/players/leaders``: the leading players in ``goals``, ``seven_m_goals``, ``assists`` or
        ``two_min``, by season, country or position. Plan: Results."""
        return self._get("/v1/players/leaders", stat=stat, season=season, country=country, gender=gender,
                         competition=competition, position=position, limit=limit)

    def goalkeepers(self, season: Optional[str] = None, *, country: Optional[str] = None,
                    gender: Optional[str] = None, competition: Optional[str] = None, min_shots: Optional[int] = None,
                    limit: Optional[int] = None) -> R:
        """``GET /v1/goalkeepers/leaders``: the best save rates over every competition, a season or a country.
        Plan: Results."""
        return self._get("/v1/goalkeepers/leaders", season=season, country=country, gender=gender,
                         competition=competition, min_shots=min_shots, limit=limit)


class Referees(_Resource[R]):
    """Referees."""

    def list(self, q: Optional[str] = None, *, country: Optional[str] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/referees``: referees by name or country. Plan: Free."""
        return self._get("/v1/referees", q=q, country=country, per_page=per_page, page=page, cursor=cursor)

    def get(self, referee_id: str) -> R:  # noqa: A002
        """``GET /v1/referees/{id}``: one referee: countries, and matches held. Plan: Free."""
        return self._get("/v1/referees/{id}", id=referee_id)

    def matches(self, referee_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,  # noqa: A002
                cursor: Optional[str] = None) -> R:
        """``GET /v1/referees/{id}/matches``: every result a referee took charge of, newest first. Plan:
        Results."""
        return self._get("/v1/referees/{id}/matches", id=referee_id, per_page=per_page, page=page, cursor=cursor)

    def stats(self, referee_id: str) -> R:  # noqa: A002
        """``GET /v1/referees/{id}/stats``: a referee's home win rate, goals, suspensions and 7 metre throws a
        match. Plan: Results."""
        return self._get("/v1/referees/{id}/stats", id=referee_id)


class Venues(_Resource[R]):
    """Halls."""

    def list(self, q: Optional[str] = None, *, country: Optional[str] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/venues``: halls by name or country. Plan: Free."""
        return self._get("/v1/venues", q=q, country=country, per_page=per_page, page=page, cursor=cursor)

    def get(self, venue_id: str) -> R:  # noqa: A002
        """``GET /v1/venues/{id}``: one hall: its home teams and crowds. Plan: Results."""
        return self._get("/v1/venues/{id}", id=venue_id)

    def matches(self, venue_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,  # noqa: A002
                cursor: Optional[str] = None) -> R:
        """``GET /v1/venues/{id}/matches``: every result played at a hall, newest first. Plan: Results."""
        return self._get("/v1/venues/{id}/matches", id=venue_id, per_page=per_page, page=page, cursor=cursor)


class Countries(_Resource[R]):
    """Countries."""

    def list(self) -> R:
        """``GET /v1/countries``: every country and group held, with its matches and dates. Plan: Free."""
        return self._get("/v1/countries")

    def competitions(self, code: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                     cursor: Optional[str] = None) -> R:
        """``GET /v1/countries/{code}/competitions``: every competition of a country, the busiest first. Plan:
        Free."""
        return self._get("/v1/countries/{code}/competitions", code=code, per_page=per_page, page=page, cursor=cursor)


class Ratings(_Resource[R]):
    """Team ratings."""

    def list(self, country: str, gender: Optional[str] = None, *, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/ratings``: the teams of a country by rating: goals better than its average team. Plan:
        Results."""
        return self._get("/v1/ratings", country=country, gender=gender, per_page=per_page, page=page, cursor=cursor)


class Stats(_Resource[R]):
    """Questions asked of the whole archive."""

    def home_advantage(self, country: Optional[str] = None, *, competition: Optional[str] = None,
                       season: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                       cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/home-advantage``: home wins, draws, away wins and goals, by country and season.
        Plan: Results."""
        return self._get("/v1/stats/home-advantage", country=country, competition=competition, season=season,
                         per_page=per_page, page=page, cursor=cursor)

    def half_time(self, country: Optional[str] = None, *, competition: Optional[str] = None,
                  season: Optional[str] = None) -> R:
        """``GET /v1/stats/half-time-full-time``: how often each half-time lead held, with the comebacks.
        Plan: Results."""
        return self._get("/v1/stats/half-time-full-time", country=country, competition=competition, season=season)


class Database(_Resource[R]):
    """What is held, and what changed."""

    def completeness(self, country: Optional[str] = None, *, season: Optional[str] = None,
                     competition: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                     cursor: Optional[str] = None) -> R:
        """``GET /v1/meta/completeness``: how complete each competition season is, field by field. Plan:
        Free."""
        return self._get("/v1/meta/completeness", country=country, season=season, competition=competition,
                         per_page=per_page, page=page, cursor=cursor)

    def seasons(self) -> R:
        """``GET /v1/meta/seasons``: every season held, newest first, with its countries. Plan: Free."""
        return self._get("/v1/meta/seasons")

    def updates(self, since: Union[str, datetime], *, country: Optional[str] = None,
                competition: Optional[str] = None, team: Optional[str] = None, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/updates``: matches added or changed since a time, up to 7 days back, oldest change first.
        Plan: Results."""
        return self._get("/v1/updates", since=since, country=country, competition=competition, team=team,
                         per_page=per_page, page=page, cursor=cursor)


class Account(_Resource[R]):
    """Your key."""

    def usage(self) -> R:
        """``GET /v1/usage``: the plan, calls used, the limits and how far back results reach. Not counted as
        a call. Plan: Free."""
        return self._get("/v1/usage")
