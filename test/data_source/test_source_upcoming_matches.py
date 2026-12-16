from datetime import date

import pandas as pd
import pytest
import requests

import data_source.source_upcoming_matches as up
from utils.constants.data_frames import Column


class FakeResponse:
    def __init__(self, payload, ok=True):
        self._payload = payload
        self._ok = ok

    def raise_for_status(self):
        if not self._ok:
            raise requests.exceptions.HTTPError("500 Server Error")

    def json(self):
        return self._payload


class TestTeamName:
    def test_dict(self):
        assert up._team_name({"name": "Arsenal"}) == "Arsenal"

    def test_stringable(self):
        class Team:
            def __str__(self):
                return "Chelsea"

        assert up._team_name(Team()) == "Chelsea"

    def test_plain_string(self):
        assert up._team_name("Liverpool") == "Liverpool"

    def test_team_not_present(self):
        with pytest.raises(KeyError, match="Team name not present in team dictionary"):
            up._team_name({"not_team": "Liverpool"})


class TestGetMatchesPlayedToday:
    def test_aggregates_per_league(self, monkeypatch):
        calls = []

        def fake_get(url, headers=None, params=None):
            calls.append({"url": url, "headers": headers, "params": params})
            return FakeResponse([{"id": 1, "league": params["league"]}])

        monkeypatch.setattr(up.requests, "get", fake_get)
        res = up.get_matches_played_today("KEY", ["epl", "bundesliga"], day=date(2025, 9, 1))

        assert set(res.keys()) == {"epl", "bundesliga"}
        assert res["epl"] == [{"id": 1, "league": "epl"}]
        assert res["bundesliga"] == [{"id": 1, "league": "bundesliga"}]
        assert len(calls) == 2
        for call in calls:
            assert call["url"] == "https://api.api-ninjas.com/v1/soccermatches"
            assert call["headers"] == {"X-Api-Key": "KEY"}
            assert call["params"]["date"] == "2025-09-01"

    def test_default_day_is_today(self, monkeypatch):
        class FakeDate(date):
            @classmethod
            def today(cls):
                return date(2025, 5, 5)

        monkeypatch.setattr(up, "date", FakeDate)
        seen = {}

        def fake_get(url, headers=None, params=None):
            seen.update(params)
            return FakeResponse([])

        monkeypatch.setattr(up.requests, "get", fake_get)
        up.get_matches_played_today("KEY", ["epl"])
        assert seen["date"] == "2025-05-05"

    def test_request_error_yields_empty_list(self, monkeypatch):
        def fake_get(url, headers=None, params=None):
            raise requests.exceptions.ConnectionError("down")

        monkeypatch.setattr(up.requests, "get", fake_get)
        res = up.get_matches_played_today("KEY", ["epl"], day=date(2025, 9, 1))
        assert res == {"epl": []}

    def test_http_error_yields_empty_list(self, monkeypatch):
        monkeypatch.setattr(up.requests, "get", lambda *a, **k: FakeResponse([], ok=False))
        res = up.get_matches_played_today("KEY", ["epl"], day=date(2025, 9, 1))
        assert res == {"epl": []}


class TestGetMatchesPlayedTodayDataframe:
    def test_builds_dataframe(self, monkeypatch):
        matches = {
            "epl": [
                {"season": "2025", "date": "2025-09-01", "time": "20:00",
                 "home_team": {"name": "Arsenal"}, "away_team": {"name": "Chelsea"}},
                {"date": "2025-09-01", "time": "17:30",
                 "home_team": {"name": "Liverpool"}, "away_team": {"name": "Everton"}},
            ],
            "bundesliga": [
                {"season": "2026", "date": "2025-09-01", "time": "18:30",
                 "home_team": {"name": "Bayern Munich"}, "away_team": {"name": "Dortmund"}},
            ],
        }
        monkeypatch.setattr(up, "get_matches_played_today", lambda *a, **k: matches)
        df = up.get_matches_played_today_dataframe("KEY", ["epl", "bundesliga"], day=date(2025, 9, 1))

        assert list(df.columns) == [Column.LEAGUE, Column.SEASON, Column.DATE,
                                    Column.TIME, Column.HT, Column.AT]
        assert len(df) == 3

        row = df.iloc[0]
        assert row[Column.LEAGUE] == "epl"
        assert row[Column.SEASON] == 2526
        assert row[Column.DATE] == "2025-09-01"
        assert row[Column.TIME] == "20:00"
        assert row[Column.HT] == "Arsenal"
        assert row[Column.AT] == "Chelsea"

        assert pd.isna(df.iloc[1][Column.SEASON])
        assert df.iloc[2][Column.SEASON] == 2627

    def test_empty_result(self, monkeypatch):
        monkeypatch.setattr(up, "get_matches_played_today", lambda *a, **k: {"epl": []})
        df = up.get_matches_played_today_dataframe("KEY", ["epl"])
        assert df.empty
        assert list(df.columns) == [Column.LEAGUE, Column.SEASON, Column.DATE,
                                    Column.TIME, Column.HT, Column.AT]
