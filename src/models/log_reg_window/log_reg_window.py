"""
Train a logistic regression on a sliding window of match results.

Training is defined via training.toml file
"""

import lzma
import pickle
from pathlib import Path

import sklearn as sk

from models.log_reg_window import create_train_data
import utils.converters.leagues as leagues
import window_model
from utils.model_config import TrainingParser, TrainingConfig

MODEL_DIR = Path(__file__).parent


def parse_args() -> TrainingConfig:
    """
    Parses the CLI arguments and the training TOML config.

    Returns:
        TrainingConfig: config object with .general, .training, .grid and .model
            dict attributes from training.toml.
    """
    parser = TrainingParser(
        description="Train logistic regression on a sliding window of match results. ",
        config_path=MODEL_DIR / "training.toml")
    parser.add_section("grid")
    parser.add_section("model")
    return parser.parse()


def main(cfg: TrainingConfig):
    """
    Trains and validates a window model for each window size, saves the best one.

    For every window size in cfg.training["window_sizes"] a training matrix is built,
    split into train/validation, and a GridSearchCV over the polynomial degrees is
    fitted. The model with the lowest validation log loss is pickled (lzma-compressed)
    to cfg.training["output_path"].

    Parameters:
        cfg (TrainingConfig): experiment definition from training.toml
    """
    general = cfg.general
    training = cfg.training
    grid = cfg.grid
    model_cfg = cfg.model

    fd_leagues = [leagues.to_football_data(league) for league in general.get("leagues", ["E0", "D1"])]
    verbose = general.get("verbose", 1)

    seasons = training["seasons"]
    test_size = training.get("test_size", 0.25)
    seed = training.get("seed", 42)
    output_path = training.get("output_path", "log_reg_window.model")
    window_sizes = training.get("window_sizes", [3, 4, 5])

    poly_degrees = grid.get("poly_degrees", [2, 3])
    cv_splits = grid.get("cv_splits", 5)
    scoring = grid.get("scoring", "neg_log_loss")
    grid_n_jobs = grid.get("n_jobs", -1)
    grid_verbose = grid.get("verbose", 0)

    cs = model_cfg.get("cs", 10)
    l1_ratios = model_cfg.get("l1_ratios", [0.0, 0.5, 1.0])
    model_cv = model_cfg.get("cv", 5)
    solver = model_cfg.get("solver", "saga")
    max_iter = model_cfg.get("max_iter", 2000)
    model_n_jobs = model_cfg.get("n_jobs", 8)
    model_verbose = model_cfg.get("verbose", 0)

    best_model = None
    best_log_loss = float("inf")

    for sz in window_sizes:
        X_data, y_data = create_train_data.create_windows_train_data(fd_leagues, seasons, window=sz)
        X_train, X_validate, y_train, y_validate = sk.model_selection.train_test_split(
            X_data, y_data, test_size=test_size, shuffle=True, random_state=seed
        )

        col_transform = sk.compose.ColumnTransformer([
            ("one_hot_home", sk.preprocessing.OneHotEncoder(), slice(0, sz)),
            ("poly_home", sk.preprocessing.PolynomialFeatures(degree=2, interaction_only=True), slice(0, sz)),
            ("one_hot_away", sk.preprocessing.OneHotEncoder(), slice(sz, 2 * sz)),
            ("poly_away", sk.preprocessing.PolynomialFeatures(degree=2, interaction_only=True), slice(sz, 2 * sz))
        ])

        pipe = sk.pipeline.Pipeline([
            ("transformer", col_transform),
            ("model", sk.linear_model.LogisticRegressionCV(
                Cs=cs, l1_ratios=tuple(l1_ratios), cv=model_cv, scoring=scoring,
                n_jobs=model_n_jobs, solver=solver, max_iter=max_iter,
                random_state=seed, verbose=model_verbose, use_legacy_attributes=True))
        ])

        param_grid = {
            "transformer__poly_home__degree": poly_degrees,
            "transformer__poly_away__degree": poly_degrees
        }
        cv = sk.model_selection.StratifiedKFold(n_splits=cv_splits, shuffle=True, random_state=seed)
        grid_search = sk.model_selection.GridSearchCV(pipe, param_grid, cv=cv, scoring=scoring,
                                                      n_jobs=grid_n_jobs, verbose=grid_verbose)

        grid_search.fit(X_train, y_train)

        pred = grid_search.predict_proba(X_validate)
        log_loss = sk.metrics.log_loss(y_validate, pred)

        if verbose >= 1:
            print(f"window size {sz}, log loss: {log_loss}")

        if log_loss < best_log_loss:
            best_model = window_model.WindowModel(sz, grid_search.best_estimator_)
            best_log_loss = log_loss

    if best_model is not None:
        with lzma.open(output_path, "wb") as f:
            pickle.dump(best_model, f)
        if verbose >= 1:
            print(f"best log loss: {best_log_loss}, model saved to {output_path}")


if __name__ == "__main__":
    main(parse_args())
