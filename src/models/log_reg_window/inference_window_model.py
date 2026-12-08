import lzma
import os
import pickle
from pathlib import Path

import numpy as np
import pandas as pd

from models.log_reg_window import create_train_data
import data_source.source_upcoming_matches as upcoming
import utils.converters.leagues as leagues
import utils.converters.seasons as seasons
import utils.converters.teams as teams
import window_model
from utils.constants.data_frames import Column
from utils.constants.general import convert_target_res_val
from utils.model_config import InferenceParser, InferenceConfig

"""
Inference on WindowModel, config defined in inference.toml.

Pass the config file via --config, set API Ninjas key via --api-key or
export it as a environment variable.
"""

MODEL_DIR = Path(__file__).parent / "log_reg_window"


def load_model(path: Path) -> window_model.WindowModel:
    """
    Loads a WindowModel from specified file.

    Args:
        path (Path): Path to WindowModel.

    Returns:
        window_model.WindowModel: Loaded instance.

    """
    with lzma.open(path, "rb") as f:
        return pickle.load(f)


def parse_args() -> tuple[InferenceConfig, str | None]:
    """
    Parses the CLI arguments and the inference TOML config.

    Returns:
        tuple[InferenceConfig, str | None]: config object with .general and .inference
            dict attributes from inference.toml, and the API Ninjas key (--api-key,
            api_key in the config, or API_NINJAS_KEY env var, in that order).
    """
    parser = InferenceParser(
        description="Run inference with a saved WindowModel on today's matches. ",
        config_path=MODEL_DIR / "inference.toml")
    parser.add_argument("--api-key", default=None,
                        help="API Ninjas key (or set the API_NINJAS_KEY env var or api_key in the config).")
    cfg = parser.parse()
    cli = parser.parse_args()
    api_key = cli.api_key or cfg.inference.get("api_key") or os.environ.get("API_NINJAS_KEY")
    return cfg, api_key


def main(cfg: InferenceConfig, api_key: str | None):
    """
    Runs the inference on WindowModel.

    Args:
        cfg (InferenceConfig): run definition from inference.toml.
        api_key (str | None): API Ninjas key.
    """
    if not api_key:
        raise SystemExit("API Ninjas key required: pass --api-key, set API_NINJAS_KEY or api_key in the config")

    model_path = cfg.inference.get("model_path", "log_reg_window_trained.model")
    output_path = cfg.inference.get("output_path", "predictions.csv")

    model = load_model(Path(model_path))
    print(f"loaded {model_path}: window_size={model.window_size}")

    api_leagues = [leagues.to_api_ninjas(league) for league in cfg.general.get("leagues", ["E0", "D1"])]
    fixtures = upcoming.get_matches_played_today_dataframe(api_key, api_leagues)
    if fixtures.empty:
        print("no matches today")
        return

    fixtures[Column.HT] = fixtures[Column.HT].map(teams.to_football_data)
    fixtures[Column.AT] = fixtures[Column.AT].map(teams.to_football_data)

    out = fixtures[[Column.DATE, Column.TIME, Column.HT, Column.AT]].copy()
    out[Column.PH] = np.nan
    out[Column.PD] = np.nan
    out[Column.PA] = np.nan

    for league, group in fixtures.groupby(Column.LEAGUE):
        api_season = group[Column.SEASON].iloc[0]
        if api_season is None or (isinstance(api_season, float) and np.isnan(api_season)):
            print(f"no season reported for league {league}, skipping")
            continue
        season = seasons.api_ninjas_to_football_data(int(api_season))
        fd_league = leagues.to_football_data(league)
        windows = create_train_data.create_windows_for_fixtures([fd_league], season, group, model.window_size)

        keys = list(windows)
        X = np.array([windows[ht_at][0] + windows[ht_at][1] for ht_at in keys])

        proba = model.predict_proba(X)
        out.loc[group.index, [Column.PH, Column.PD, Column.PA]] = proba

    out = out.dropna(subset=[Column.PH])
    if out.empty:
        print("no matches with known history")
        return

    out[Column.PRED] = [convert_target_res_val(i)
                        for i in np.argmax(out[[Column.PH, Column.PD, Column.PA]].to_numpy(), axis=1)]

    pd.set_option("display.width", 120)
    print(out.to_string(index=False))

    out.to_csv(output_path, index=False)
    print(f"predictions written to {output_path}")


if __name__ == "__main__":
    main(*parse_args())
