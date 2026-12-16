import lzma
import pickle

import numpy as np

from models.log_reg_window import create_train_data as ctd
from models.log_reg_window import log_reg_window as lrw
from models.log_reg_window import window_model
from utils.model_config import TrainingConfig


def make_cfg(tmp_path, verbose=0):
    return TrainingConfig(
        general={"leagues": ["E0"], "verbose": verbose},
        sections={
            "training": {
                "seasons": [2526],
                "test_size": 0.25,
                "seed": 42,
                "output_path": str(tmp_path / "model.model"),
                "window_sizes": [2],
            },
            "grid": {"poly_degrees": [2], "cv_splits": 2, "scoring": "neg_log_loss",
                     "n_jobs": 1, "verbose": 0},
            "model": {"cs": 2, "l1_ratios": [0.0, 1.0], "cv": 2, "solver": "saga",
                      "max_iter": 500, "n_jobs": 1, "verbose": 0},
        },
    )


class TestMain:
    def test_trains_and_saves_model(self, tmp_path, monkeypatch, capsys):
        def fake_create(leagues, seasons, window):
            assert leagues == ["E0"]
            X = np.arange(48 * 2 * window).reshape(48, 2 * window) % 3
            y = np.tile(np.arange(3), 16)
            return X, y

        monkeypatch.setattr(ctd, "create_windows_train_data", fake_create)
        cfg = make_cfg(tmp_path, verbose=1)
        lrw.main(cfg)

        out = tmp_path / "model.model"
        assert out.exists()
        with lzma.open(out, "rb") as f:
            model = pickle.load(f)
        assert isinstance(model, window_model.WindowModel)
        assert model.window_size == 2