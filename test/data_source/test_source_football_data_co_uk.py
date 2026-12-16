import pandas as pd
import pytest

import data_source.source_football_data_co_uk as fd
from utils.constants.data_frames import Column


def fail_fetch(*args, **kwargs):
    raise AssertionError("fetch_data must not be called")


class TestBuildUrl:
    @pytest.mark.parametrize("league,season,expected", [
        ("E0", 2526, "https://football-data.co.uk/mmz4281/2526/E0.csv"),
        ("D1", 2425, "https://football-data.co.uk/mmz4281/2425/D1.csv"),
        ("SP1", 9900, "https://football-data.co.uk/mmz4281/9900/SP1.csv"),
    ])
    def test_url(self, league, season, expected):
        assert fd._build_url(league, season) == expected


class TestGetLeagueSeason:
    def test_returns_requested_columns_and_adds_season(self, monkeypatch):
        full = pd.DataFrame({
            Column.LEAGUE: ["E0", "E0"],
            Column.DATE: ["01/01/2025", "02/01/2025"],
            Column.HT: ["A", "B"],
            Column.AT: ["B", "A"],
            Column.FTR: ["H", "D"],
            "Extra": [1, 2],
        })

        def fake_read_csv(url, usecols=None):
            assert url == "https://football-data.co.uk/mmz4281/2526/E0.csv"
            return full[list(usecols)]

        monkeypatch.setattr(pd, "read_csv", fake_read_csv)
        cols = [Column.DATE, Column.HT, Column.AT, Column.FTR]
        res = fd._get_league_season("E0", 2526, cols, include_season=True)
        assert list(res.columns) == cols + [Column.SEASON]
        assert (res[Column.SEASON] == 2526).all()

    def test_include_season_false(self, monkeypatch):
        full = pd.DataFrame({Column.HT: ["A"], Column.AT: ["B"], Column.FTR: ["H"]})
        monkeypatch.setattr(pd, "read_csv", lambda url, usecols=None: full[list(usecols)])
        res = fd._get_league_season("E0", 2526, [Column.HT, Column.AT], include_season=False)
        assert list(res.columns) == [Column.HT, Column.AT]

    def test_invalid_columns_raise_value_error(self, monkeypatch):
        def fake_read_csv(*args, **kwargs):
            raise ValueError("usecols must contain valid columns")

        monkeypatch.setattr(pd, "read_csv", fake_read_csv)
        with pytest.raises(ValueError, match="Invalid columns specified"):
            fd._get_league_season("E0", 2526, [Column.HT], include_season=False)


class TestFetchData:
    def test_concatenates_league_seasons_and_writes_csv(self, tmp_path, monkeypatch):
        def fake_get(league, season, columns, include_season):
            df = pd.DataFrame({c: [f"{league}-{season}"] for c in columns})
            if include_season:
                df[Column.SEASON] = season
            return df

        monkeypatch.setattr(fd, "_get_league_season", fake_get)
        out = tmp_path / "out.csv"
        cols = [Column.HT, Column.AT, Column.FTR]
        fd.fetch_data(["E0", "D1"], [2526], str(out), cols, include_season=True)

        res = pd.read_csv(out)
        assert len(res) == 2
        assert list(res.columns) == [str(c) for c in cols] + [str(Column.SEASON)]
        assert (res[Column.SEASON] == 2526).all()
        assert set(res[Column.HT]) == {"E0-2526", "D1-2526"}


class TestDownloadData:
    COLS = [Column.DATE, Column.HT, Column.AT, Column.FTR]

    def test_cache_hit_reads_existing_file(self, tmp_path, monkeypatch):
        csv = tmp_path / "data.csv"
        pd.DataFrame({
            Column.DATE: ["01/01/2025"],
            Column.HT: ["A"],
            Column.AT: ["B"],
            Column.FTR: ["H"],
            "Extra": ["x"],
        }).to_csv(csv, index=False)

        monkeypatch.setattr(fd, "fetch_data", fail_fetch)
        res = fd.download_data(["E0"], [2526], columns=self.COLS, file_path=str(csv))
        assert list(res.columns) == self.COLS
        assert len(res) == 1

    def test_cache_miss_downloads(self, tmp_path, monkeypatch):
        csv = tmp_path / "data.csv"

        def fake_fetch(leagues, seasons, file_path, columns, include_season):
            pd.DataFrame({c: ["v"] for c in columns}).to_csv(file_path, index=False)

        monkeypatch.setattr(fd, "fetch_data", fake_fetch)
        res = fd.download_data(["E0"], [2526], columns=self.COLS, file_path=str(csv))
        assert csv.exists()
        assert list(res.columns) == [str(c) for c in self.COLS]

    def test_force_download_ignores_cache(self, tmp_path, monkeypatch):
        csv = tmp_path / "data.csv"
        pd.DataFrame({c: ["old"] for c in self.COLS}).to_csv(csv, index=False)
        calls = []

        def fake_fetch(leagues, seasons, file_path, columns, include_season):
            calls.append(1)
            pd.DataFrame({c: ["new"] for c in columns}).to_csv(file_path, index=False)

        monkeypatch.setattr(fd, "fetch_data", fake_fetch)
        res = fd.download_data(["E0"], [2526], columns=self.COLS, file_path=str(csv), force_download=True)
        assert calls == [1]
        assert res[Column.HT].iloc[0] == "new"

    def test_missing_columns_triggers_refetch(self, tmp_path, monkeypatch):
        csv = tmp_path / "data.csv"
        pd.DataFrame({Column.DATE: ["01/01/2025"], Column.HT: ["A"]}).to_csv(csv, index=False)
        requested = [Column.DATE, Column.HT, Column.FTR]
        calls = []

        def fake_fetch(leagues, seasons, file_path, columns, include_season):
            calls.append(list(columns))
            pd.DataFrame({
                Column.DATE: ["01/01/2025"],
                Column.HT: ["A"],
                Column.FTR: ["H"],
            }).to_csv(file_path, index=False)

        monkeypatch.setattr(fd, "fetch_data", fake_fetch)
        res = fd.download_data(["E0"], [2526], columns=requested, file_path=str(csv))
        assert calls, "existing file lacks a requested column, fetch_data must be called"
        assert list(res.columns) == requested
        assert res[Column.FTR].iloc[0] == "H"

    def test_default_columns(self, tmp_path, monkeypatch):
        csv = tmp_path / "data.csv"
        default_cols = [Column.LEAGUE, Column.DATE, Column.HT, Column.AT,
                        Column.FTHG, Column.FTAG, Column.FTR]
        pd.DataFrame({c: ["v"] for c in default_cols}).to_csv(csv, index=False)
        monkeypatch.setattr(fd, "fetch_data", fail_fetch)
        res = fd.download_data(["E0"], [2526], file_path=str(csv))
        assert list(res.columns) == default_cols
