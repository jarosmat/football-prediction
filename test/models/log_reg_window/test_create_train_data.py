import numpy as np
import pandas as pd
import pytest

from models.log_reg_window import create_train_data as ctd
from utils.constants.data_frames import Column
from utils.constants.general import MatchRes, convert_res_val, convert_res_val_target


def make_matches(rows):
    """rows: list of (date_str, home, away, ftr)"""
    return pd.DataFrame({
        Column.LEAGUE: ["E0"] * len(rows),
        Column.DATE: pd.to_datetime([r[0] for r in rows]),
        Column.HT: [r[1] for r in rows],
        Column.AT: [r[2] for r in rows],
        Column.FTR: [r[3] for r in rows],
    })


def with_str_dates(df):
    """download_data returns raw csv data, dates as dd/mm/yyyy strings."""
    return df.assign(**{Column.DATE: df[Column.DATE].dt.strftime("%d/%m/%Y")})


@pytest.fixture
def three_matches():
    return make_matches([
        ("2025-01-01", "A", "B", MatchRes.HWIN),
        ("2025-01-02", "C", "A", MatchRes.DRAW),
        ("2025-01-03", "B", "C", MatchRes.AWIN),
    ])


class TestMatchesIteratorForward:
    def test_first_match_window_is_minus_ones(self, three_matches):
        it = ctd.MatchesIterator(three_matches, window=2)
        X, y = next(it)
        assert np.array_equal(X, np.array([-1, -1, -1, -1]))
        assert y == 0

    def test_exact_sequence(self, three_matches):
        out = list(ctd.MatchesIterator(three_matches, window=2))
        X = np.array([x for x, _ in out])
        y = np.array([y for _, y in out])
        assert np.array_equal(X, np.array([
            [-1, -1, -1, -1],
            [-1, -1, -1, convert_res_val(True, MatchRes.HWIN)],
            [-1, convert_res_val(False, MatchRes.HWIN), -1, convert_res_val(True, MatchRes.DRAW)],
        ]))
        assert np.array_equal(y, np.array([0, 1, 2]))

    def test_sorts_by_date(self):
        df = make_matches([
            ("2025-01-03", "B", "C", MatchRes.AWIN),
            ("2025-01-01", "A", "B", MatchRes.HWIN),
            ("2025-01-02", "C", "A", MatchRes.DRAW),
        ])
        out = list(ctd.MatchesIterator(df, window=2))
        assert [y for _, y in out] == [convert_res_val_target(MatchRes.HWIN), convert_res_val_target(MatchRes.DRAW),
                                       convert_res_val_target(MatchRes.AWIN)]

    def test_invalid_results_are_skipped(self, capsys):
        df = make_matches([
            ("2025-01-01", "A", "B", MatchRes.HWIN),
            ("2025-01-02", "C", "D", "X"),
            ("2025-01-03", "B", "C", MatchRes.AWIN),
        ])
        out = list(ctd.MatchesIterator(df, window=1))
        assert len(out) == 2
        assert "Invalid value of MatchRes enum: X" in capsys.readouterr().out
        X2, y2 = out[1]
        assert np.array_equal(X2, np.array([2, -1]))
        assert y2 == 2

    def test_window_larger_than_history_pads_with_minus_one(self):
        df = make_matches([("2025-01-01", "A", "B", MatchRes.HWIN)])
        X, y = next(ctd.MatchesIterator(df, window=5))
        assert np.array_equal(X, np.array([-1] * 10))
        assert y == 0

    def test_empty_frame(self):
        df = make_matches([])
        assert list(ctd.MatchesIterator(df, window=2)) == []


class TestMatchesIteratorReverse:
    def test_reverse_equals_reversed_forward(self, three_matches):
        fwd = [(x.copy(), y) for x, y in ctd.MatchesIterator(three_matches, window=2)]
        rev = [(x.copy(), y) for x, y in ctd.MatchesIterator(three_matches, window=2, reverse=True)]
        assert len(fwd) == len(rev)
        for (xf, yf), (xr, yr) in zip(reversed(fwd), rev):
            assert np.array_equal(xf, xr)
            assert yf == yr

    @pytest.mark.parametrize("window", [1, 3, 5])
    def test_reverse_on_larger_frame(self, window):
        rows = [
            ("2025-01-01", "A", "B", MatchRes.HWIN),
            ("2025-01-02", "C", "D", MatchRes.DRAW),
            ("2025-01-03", "A", "C", MatchRes.AWIN),
            ("2025-01-04", "B", "D", MatchRes.HWIN),
            ("2025-01-05", "B", "C", MatchRes.DRAW),
            ("2025-01-06", "A", "D", MatchRes.HWIN),
            ("2025-01-07", "C", "A", "X"),
            ("2025-01-08", "B", "D", MatchRes.AWIN),
        ]
        df = make_matches(rows)
        fwd = [(x.copy(), y) for x, y in ctd.MatchesIterator(df, window=window)]
        rev = [(x.copy(), y) for x, y in ctd.MatchesIterator(df, window=window, reverse=True)]
        assert len(fwd) == len(rev) == 7
        for (xf, yf), (xr, yr) in zip(reversed(fwd), rev):
            assert np.array_equal(xf, xr)
            assert yf == yr


class TestBuildTeamForm:
    def test_shapes_and_targets(self, three_matches):
        X, y = ctd._build_team_form(three_matches, window=2)
        assert X.shape == (3, 4)
        assert y.shape == (3,)
        assert np.array_equal(y, np.array([0, 1, 2]))


class TestCreateWindowsTrainData:
    def test_uses_downloaded_data(self, three_matches, monkeypatch):
        monkeypatch.setattr(ctd.fd, "download_data", lambda *a, **k: with_str_dates(three_matches))
        X, y = ctd.create_windows_train_data(["E0"], [2526], window=2)
        assert X.shape == (3, 4)
        assert np.array_equal(y, np.array([0, 1, 2]))
        assert np.array_equal(X[2], np.array([-1, 2, -1, 1]))


class TestCreateWindowsForFixtures:
    def test_fixture_forms(self, three_matches, monkeypatch):
        monkeypatch.setattr(ctd.fd, "download_data", lambda *a, **k: with_str_dates(three_matches))
        fixtures = pd.DataFrame({
            Column.HT: ["A", "C"],
            Column.AT: ["B", "D"],
        })
        res = ctd.create_windows_for_fixtures(["E0"], 2526, fixtures, window=2)

        assert set(res.keys()) == {("A", "B"), ("C", "D")}
        assert res[("A", "B")][0] == [0, 1]
        assert res[("A", "B")][1] == [2, 2]
        assert res[("C", "D")][0] == [1, 0]
        assert res[("C", "D")][1] == [-1, -1]
