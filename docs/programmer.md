# API Reference
Generated from docstrings in Google format.
## `data_source.source_football_data_co_uk`

### `def fetch_data`

```python
def fetch_data(leagues: list[str], seasons: list[int], file_path: str, columns: list[Column], include_season: bool = True)
```

Fetches specified columns about leagues in seasons from football-data.co.uk and saves the data into file.

**Parameters:**

- `leagues` (`list[str]`): Leagues to fetch the data about.
- `seasons` (`list[int]`): Seasons of the leagues to fetch the data about.
- `file_path` (`str`): Where to save the downloaded data.
- `columns` (`list[Column]`): What columns to include in the resulting DataFrame.
- `include_season` (`bool`): If the season should be included as a column of the DataFrame.

### `def download_data`

```python
def download_data(leagues: list[str], seasons: list[int], columns: list[Column] | None = None, file_path: str = 'football-data-co.csv', force_download: bool = False, include_season: bool = True) -> pd.DataFrame
```

Fetches specified columns about leagues in seasons from football-data.co.uk and saves the data into file.
First checks whether a specified file_path is already present and contains requested data, if it does, just read the
existing data, otherwise fetches the data from the internet.

**Parameters:**

- `leagues` (`list[str]`): Leagues to fetch the data about.
- `seasons` (`list[int]`): Seasons of the leagues to fetch the data about.
- `file_path` (`str`): Where to save the downloaded data.
- `columns` (`list[Column]`): What columns to include in the resulting DataFrame.
- `force_download` (`bool`): If set to True data is downloaded even if the csv file containing specified data exists.
- `include_season` (`bool`): If the season should be included as a column of the DataFrame.

**Returns:**

- `pd.DataFrame`: DataFrame containing the specified data.

## `data_source.source_upcoming_matches`

### `def get_matches_played_today`

```python
def get_matches_played_today(api_key: str, leagues: list[str], day: date | None = None) -> dict[str, list[dict]]
```

Fetches matches that are played on given day in specified leagues.

**Parameters:**

- `api_key` (`str`): API Ninjas API key.
- `leagues` (`list[str]`): A list of league codes.
- `day` (`date | None`): Day to fetch matches for, default is today.

**Returns:**

- `dict[str, list[dict]]`: league code -> list of raw match dicts from the API.

### `def get_matches_played_today_dataframe`

```python
def get_matches_played_today_dataframe(api_key: str, leagues: list[str], day: date | None = None) -> pd.DataFrame
```

Returns matches played on the given day.

**Parameters:**

- `api_key` (`str`): API Ninjas API key.
- `leagues` (`list[str]`): A list of league codes.
- `day` (`date | None`): Day to fetch matches for, default is today.

**Notes:**

- Team names are returned in the API Ninjas format.
- Returns the same values as `get_matches_played_today` but serialized in DataFrame.

**Returns:**

- `pd.DataFrame`: DataFrame with columns:
  - Column.LEAGUE
  - Column.SEASON
  - Column.DATE
  - Column.TIME
  - Column.HT
  - Column.AT

## `models.log_reg_window.create_train_data`

### `class MatchesIterator`

```python
class MatchesIterator:
    def __init__(df: pd.DataFrame, window: int, reverse: bool = False)
```

Iterates over matches in date order, yielding the form window of both teams and the match result.

**Parameters:**

- `df` (`pd.DataFrame`): match data, must contain the `columns` columns
- `window` (`int`): how many previous matches per team are kept in the window
- `reverse` (`bool`): if True, iterate from the newest match backwards. The yielded samples are
  the same as in forward mode (the window is still the previous matches in time), only
  their order is reversed, i.e. `list(MatchesIterator(df, w, True))` equals
  `list(reversed(list(MatchesIterator(df, w, False))))`

**Attributes:**

- `columns` (`list[Column]`): columns read from the data frame
- `window` (`int`): window size, see Parameters
- `df` (`pd.DataFrame`): the data frame, sorted by date
- `team_deque_dict` (`dict[str, deque[int]]`): per-team deque with the last `window` results
  (-1 = not enough previous matches, 0 = won, 1 = draw, 2 = lost), oldest first
- `earlier_results` (`dict[str, deque[int]]`): reverse mode only, per-team deque with discovered
  results older than the current window; refills `team_deque_dict` as matches are
  processed. Each match's result is added once (when the scan passes its row) and
  popped once (when the match itself is processed)
- `reverse` (`bool`): iteration direction, see Parameters
- `update` (`int`): index step per iteration (1 forward, -1 reverse)
- `i` (`int`): index of the next match row in `df`
- `scan` (`int`): reverse mode only, next row index the lazy scan reads (only moves downwards)

**Yields:**

- `tuple[np.ndarray, np.float64 | int]`: (X, y) where X is the concatenated home/away form
  windows and y is the target result (0 = home won, 1 = draw, 2 = away won)

#### Attributes

- `columns = [Column.LEAGUE, Column.DATE, Column.HT, Column.AT, Column.FTR]`

- `window = window`

- `df = df.sort_values(by=[Column.DATE]).reset_index(drop=True)`

- `reverse = reverse`

- `team_deque_dict: dict[str, deque[int]] = dict()`

- `update = -1 if reverse else 1`

- `i = len(self.df) - 1 if reverse else 0`

- `scan = len(self.df) - 1`

- `earlier_results: dict[str, deque[int]] = dict()`

#### Methods

#### `def __init__`

```python
def __init__(df: pd.DataFrame, window: int, reverse: bool = False)
```

---
### `def create_windows_train_data`

```python
def create_windows_train_data(leagues: list[str], seasons: list[int], window: int = 5) -> tuple[np.ndarray, np.ndarray]
```

Creates training data for just last n matches results.

**Parameters:**

- `leagues` (`list[str]`): what leagues to query.
- `seasons` (`list[int]`): what seasons to query.
- `window` (`int`): how many last matches to include.

**Returns:**

- `tuple[np.ndarray, np.ndarray]`: train values and targets, values are first n values for window of
  home team, then n values for window of away team, values are:
  -1 did not play - only for windows where there weren't enough previous matches played
  0 team won
  1 draw
  2 team lost
  Targets have values of results of those matches, values are:
  0 home won
  1 draw
  2 away won

### `def create_windows_for_fixtures`

```python
def create_windows_for_fixtures(leagues: list[str], season: int, fixtures: pd.DataFrame, window: int = 5) -> dict[tuple[str, str], tuple[list[int], list[int]]]
```

Creates feature rows for matches that have not been played yet.

**Parameters:**

- `leagues` (`list[str]`): what leagues need history
- `season` (`int`): what season to use for creating the history
- `fixtures` (`pd.DataFrame`): DataFrame with at least `Column.HT` and `Column.AT` columns (e.g. upcoming matches).
- `window` (`int`): how many last matches per team to include.

**Returns:**

- `dict[tuple[str, str], tuple[list[int], list[int]]]`: data for inference

## `models.log_reg_window.inference_window_model`

### `def load_model`

```python
def load_model(path: Path) -> window_model.WindowModel
```

Loads a WindowModel from specified file.

**Parameters:**

- `path` (`Path`): Path to WindowModel.

**Returns:**

- `window_model.WindowModel`: Loaded instance.

### `def parse_args`

```python
def parse_args() -> tuple[InferenceConfig, str | None]
```

Parses the CLI arguments and the inference TOML config.

**Returns:**

- `tuple[InferenceConfig, str | None]`: config object with .general and .inference
  dict attributes from inference.toml, and the API Ninjas key (--api-key,
  api_key in the config, or API_NINJAS_KEY env var, in that order).

### `def main`

```python
def main(cfg: InferenceConfig, api_key: str | None)
```

Runs the inference on WindowModel.

**Parameters:**

- `cfg` (`InferenceConfig`): run definition from inference.toml.
- `api_key` (`str | None`): API Ninjas key.

### Module attributes

- `MODEL_DIR = Path(__file__).parent`

## `models.log_reg_window.log_reg_window`

Train a logistic regression on a sliding window of match results.

Training is defined via training.toml file

### `def parse_args`

```python
def parse_args() -> TrainingConfig
```

Parses the CLI arguments and the training TOML config.

**Returns:**

- `TrainingConfig`: config object with .general, .training, .grid and .model
  dict attributes from training.toml.

### `def main`

```python
def main(cfg: TrainingConfig)
```

Trains and validates a window model for each window size, saves the best one.

For every window size in cfg.training["window_sizes"] a training matrix is built,
split into train/validation, and a GridSearchCV over the polynomial degrees is
fitted. The model with the lowest validation log loss is pickled (lzma-compressed)
to cfg.training["output_path"].

**Parameters:**

- `cfg` (`TrainingConfig`): experiment definition from training.toml

### Module attributes

- `MODEL_DIR = Path(__file__).parent`

## `models.log_reg_window.window_model`

### `class WindowModel`

```python
class WindowModel:
    def __init__(window_size: int, pipeline)
```

Model for window of last match results.

**Attributes:**

- `window_size` (`int`): how many last matches are in the window
- `pipeline` (`sklearn Pipeline`): the fitted sklearn Pipeline.

#### Attributes

- `window_size = window_size`

- `pipeline = pipeline`

#### Methods

#### `def __init__`

```python
def __init__(window_size: int, pipeline)
```

#### `def predict`

```python
def predict(X_data)
```

#### `def predict_proba`

```python
def predict_proba(X_data)
```

---
## `utils.model_config`

Argparse-based configuration for model scripts configuration in TOML. For training
use TrainingParser, for inference use InferenceParser. Every part of TOML config
is an attribute of the resulting config object. TOML sections not specified by
`add_section` are ignored.

### `class DefaultConfig`

```python
class DefaultConfig:
    def __init__(general: dict, sections: dict[str, dict])
```

#### Attributes

- `general = general`

#### Methods

#### `def __init__`

```python
def __init__(general: dict, sections: dict[str, dict])
```

---
### `class TrainingConfig(DefaultConfig)`

```python
class TrainingConfig(DefaultConfig):
    def __init__(general: dict, sections: dict[str, dict])
```

#### Attributes

- `training = sections.get(TRAINING_SECTION, {})`

#### Methods

#### `def __init__`

```python
def __init__(general: dict, sections: dict[str, dict])
```

---
### `class InferenceConfig(DefaultConfig)`

```python
class InferenceConfig(DefaultConfig):
    def __init__(general: dict, sections: dict[str, dict])
```

#### Attributes

- `inference = sections.get(INFERENCE_SECTION, {})`

#### Methods

#### `def __init__`

```python
def __init__(general: dict, sections: dict[str, dict])
```

---
### `class BaseParser(argparse.ArgumentParser)`

```python
class BaseParser(argparse.ArgumentParser):
    def __init__(description: str, config_path: str | Path = 'config.toml', config_type=DefaultConfig)
```

Base parser with the arguments shared by training and inference.

**Class-attributes:**

config_sections (tuple[str, ...]): TOML sections of the config file that are
    applied as argument defaults by parse(). Every section that is specified
    but not present in the config file raises an Exception.

#### Attributes

- `config_type = config_type`

- `config_sections = []`

#### Methods

#### `def __init__`

```python
def __init__(description: str, config_path: str | Path = 'config.toml', config_type=DefaultConfig)
```

#### `def add_section`

```python
def add_section(name: str)
```

#### `def parse`

```python
def parse() -> ConfigT
```

Parses config TOML, sourcing path to TOML from CLI args.

**Returns:**

- `ConfigT`: tuple[argparse.Namespace, dict]: the parsed arguments and the raw TOML data
  (empty dict if there is no config file). The raw dict holds the keys
  that are not parser arguments, e.g. [grid] or [model] tables.

---
### `class TrainingParser(BaseParser)`

```python
class TrainingParser(BaseParser):
    def __init__(description: str, config_path: Path | str = 'training.toml')
```

Parser for training scripts, includes all from BaseParser plus training.

#### Methods

#### `def __init__`

```python
def __init__(description: str, config_path: Path | str = 'training.toml')
```

---
### `class InferenceParser(BaseParser)`

```python
class InferenceParser(BaseParser):
    def __init__(description: str, config_path: Path | str = 'inference.toml')
```

Parser for inference scripts, includes all from BaseParser plus inference.

#### Methods

#### `def __init__`

```python
def __init__(description: str, config_path: Path | str = 'inference.toml')
```

---
### Module attributes

- `GENERAL_SECTION = 'general'`

- `TRAINING_SECTION = 'training'`

- `INFERENCE_SECTION = 'inference'`

- `ConfigT = TypeVar('ConfigT', bound=DefaultConfig)`

## `utils.protocols`

### `class Stringable(Protocol)`

```python
class Stringable(Protocol):
```

Protocol for duck typing that requires the parameter to implement __str__ dunder method.

---
