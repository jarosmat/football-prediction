import sys

import pytest

from utils.model_config import (
    DefaultConfig,
    InferenceConfig,
    InferenceParser,
    TrainingConfig,
    TrainingParser,
)


def write_config(tmp_path, text, name="config.toml"):
    path = tmp_path / name
    path.write_text(text)
    return path


class TestTrainingParser:
    def test_parses_all_sections(self, tmp_path, monkeypatch):
        path = write_config(tmp_path, """
[general]
leagues = ["E0"]
verbose = 1

[training]
seasons = [2526]
window_sizes = [3, 4]

[grid]
poly_degrees = [2, 3]

[model]
cs = 10
""")
        parser = TrainingParser("desc", config_path=path)
        parser.add_section("grid")
        parser.add_section("model")
        monkeypatch.setattr(sys, "argv", ["prog", "--config", str(path)])
        cfg = parser.parse()

        assert isinstance(cfg, TrainingConfig)
        assert cfg.general == {"leagues": ["E0"], "verbose": 1}
        assert cfg.training == {"seasons": [2526], "window_sizes": [3, 4]}
        assert cfg.grid == {"poly_degrees": [2, 3]}
        assert cfg.model == {"cs": 10}

    def test_unlisted_sections_are_ignored(self, tmp_path, monkeypatch):
        path = write_config(tmp_path, """
[general]
a = 1

[training]
b = 2

[extra]
c = 3
""")
        parser = TrainingParser("desc", config_path=path)
        monkeypatch.setattr(sys, "argv", ["prog", "--config", str(path)])
        cfg = parser.parse()
        assert not hasattr(cfg, "extra")

    def test_missing_general_raises(self, tmp_path, monkeypatch):
        path = write_config(tmp_path, "[training]\nb = 2\n")
        parser = TrainingParser("desc", config_path=path)
        monkeypatch.setattr(sys, "argv", ["prog", "--config", str(path)])
        with pytest.raises(ValueError):
            parser.parse()

    def test_missing_training_section_raises(self, tmp_path, monkeypatch):
        path = write_config(tmp_path, "[general]\na = 1\n")
        parser = TrainingParser("desc", config_path=path)
        monkeypatch.setattr(sys, "argv", ["prog", "--config", str(path)])
        with pytest.raises(ValueError):
            parser.parse()

    def test_default_config_path(self, tmp_path, monkeypatch):
        write_config(tmp_path, "[general]\na = 1\n\n[training]\nb = 2\n", name="training.toml")
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["prog"])
        cfg = TrainingParser("desc").parse()
        assert cfg.general == {"a": 1}
        assert cfg.training == {"b": 2}


class TestInferenceParser:
    def test_parses_sections(self, tmp_path, monkeypatch):
        path = write_config(tmp_path, """
[general]
leagues = ["epl"]

[inference]
model_path = "m.model"
api_key = "key"
""", name="inference.toml")
        parser = InferenceParser("desc", config_path=path)
        monkeypatch.setattr(sys, "argv", ["prog", "--config", str(path)])
        cfg = parser.parse()
        assert isinstance(cfg, InferenceConfig)
        assert cfg.general == {"leagues": ["epl"]}
        assert cfg.inference == {"model_path": "m.model", "api_key": "key"}

    def test_missing_inference_section_raises(self, tmp_path, monkeypatch):
        path = write_config(tmp_path, "[general]\na = 1\n")
        parser = InferenceParser("desc", config_path=path)
        monkeypatch.setattr(sys, "argv", ["prog", "--config", str(path)])
        with pytest.raises(ValueError):
            parser.parse()


class TestDefaultConfig:
    def test_sections_become_attributes(self):
        cfg = DefaultConfig({"a": 1}, {"x": {"b": 2}, "y": {"c": 3}})
        assert cfg.general == {"a": 1}
        assert cfg.x == {"b": 2}
        assert cfg.y == {"c": 3}
