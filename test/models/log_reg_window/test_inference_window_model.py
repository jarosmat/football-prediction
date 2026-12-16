import lzma
import pickle

import numpy as np
import pandas as pd
import pytest

import data_source.source_upcoming_matches as upcoming
from models.log_reg_window import create_train_data as ctd, window_model
from models.log_reg_window import inference_window_model as iwm
from utils.constants.data_frames import Column
from utils.constants.general import MatchRes
from utils.model_config import InferenceConfig


class StubPipeline:
    def predict(self, X):
        return np.zeros((len(X),), dtype=int)

    def predict_proba(self, X):
        return np.tile(np.array([[0.5, 0.3, 0.2]]), (len(X), 1))


class StubModel:
    window_size = 2

    def predict_proba(self, X):
        return np.tile(np.array([[0.7, 0.2, 0.1]]), (len(X), 1))


class TestLoadModel:
    def test_roundtrip(self, tmp_path):
        model = window_model.WindowModel(3, StubPipeline())
        path = tmp_path / "m.model"
        with lzma.open(path, "wb") as f:
            pickle.dump(model, f)
        loaded = iwm.load_model(path)
        assert isinstance(loaded, window_model.WindowModel)
        assert loaded.window_size == 3
        assert loaded.predict_proba(np.array([[0, 0, 0, 0, 0, 0]])).shape == (1, 3)


class TestMain:
    def make_cfg(self, tmp_path):
        return InferenceConfig(
            general={"leagues": ["E0"]},
            sections={"inference": {
                "model_path": str(tmp_path / "m.model"),
                "output_path": str(tmp_path / "predictions.csv"),
            }},
        )

    def fixtures_df(self):
        return pd.DataFrame({
            Column.LEAGUE: ["epl"],
            Column.SEASON: [2526],
            Column.DATE: ["2025-09-01"],
            Column.TIME: ["20:00"],
            Column.HT: ["Arsenal"],
            Column.AT: ["Chelsea"],
        })

    def test_requires_api_key(self, tmp_path):
        with pytest.raises(SystemExit):
            iwm.main(self.make_cfg(tmp_path), None)

    def test_no_matches_today_writes_nothing(self, tmp_path, monkeypatch, capsys):
        monkeypatch.setattr(iwm, "load_model", lambda p: StubModel())
        monkeypatch.setattr(upcoming, "get_matches_played_today_dataframe",
                            lambda *a, **k: pd.DataFrame(columns=[Column.LEAGUE, Column.SEASON,
                                                                  Column.DATE, Column.TIME,
                                                                  Column.HT, Column.AT]))
        iwm.main(self.make_cfg(tmp_path), "KEY")
        assert not (tmp_path / "predictions.csv").exists()

    def test_writes_predictions(self, tmp_path, monkeypatch):
        monkeypatch.setattr(iwm, "load_model", lambda p: StubModel())
        monkeypatch.setattr(upcoming, "get_matches_played_today_dataframe",
                            lambda *a, **k: self.fixtures_df())
        monkeypatch.setattr(ctd, "create_windows_for_fixtures",
                            lambda leagues, season, fixtures, window:
                            {("Arsenal", "Chelsea"): ([0, 1], [2, 0])})

        iwm.main(self.make_cfg(tmp_path), "KEY")

        out = tmp_path / "predictions.csv"
        assert out.exists()
        res = pd.read_csv(out)
        assert len(res) == 1
        row = res.iloc[0]
        assert row[Column.HT] == "Arsenal"
        assert row[Column.AT] == "Chelsea"
        assert row[Column.PH] == pytest.approx(0.7)
        assert row[Column.PD] == pytest.approx(0.2)
        assert row[Column.PA] == pytest.approx(0.1)
        assert row[Column.PRED] == MatchRes.HWIN
