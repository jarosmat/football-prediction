from collections import deque

import numpy as np
import pandas as pd

import data_source.source_football_data_co_uk as fd
from utils.constants.data_frames import Column
from utils.constants.general import convert_res_val, convert_res_val_target, MatchRes, valid_match_res


class MatchesIterator:
    """
    Iterates over matches in date order, yielding the form window of both teams and the match result.

    Parameters:
        df (pd.DataFrame): match data, must contain the `columns` columns
        window (int): how many previous matches per team are kept in the window
        reverse (bool): if True, iterate from the newest match backwards. The yielded samples are
            the same as in forward mode (the window is still the previous matches in time), only
            their order is reversed, i.e. `list(MatchesIterator(df, w, True))` equals
            `list(reversed(list(MatchesIterator(df, w, False))))`

    Attributes:
        columns (list[Column]): columns read from the data frame
        window (int): window size, see Parameters
        df (pd.DataFrame): the data frame, sorted by date
        team_deque_dict (dict[str, deque[int]]): per-team deque with the last `window` results
            (-1 = not enough previous matches, 0 = won, 1 = draw, 2 = lost), oldest first
        earlier_results (dict[str, deque[int]]): reverse mode only, per-team deque with discovered
            results older than the current window; refills `team_deque_dict` as matches are
            processed. Each match's result is added once (when the scan passes its row) and
            popped once (when the match itself is processed)
        reverse (bool): iteration direction, see Parameters
        update (int): index step per iteration (1 forward, -1 reverse)
        i (int): index of the next match row in `df`
        scan (int): reverse mode only, next row index the lazy scan reads (only moves downwards)

    Yields:
        (tuple[np.ndarray, np.float64 | int]): (X, y) where X is the concatenated home/away form
            windows and y is the target result (0 = home won, 1 = draw, 2 = away won)
    """
    columns = [Column.LEAGUE, Column.DATE, Column.HT, Column.AT, Column.FTR]
    def __init__(self, df: pd.DataFrame, window: int, reverse: bool = False):
        self.window = window
        self.df = df.sort_values(by=[Column.DATE]).reset_index(drop=True)
        self.reverse = reverse
        self.team_deque_dict: dict[str, deque[int]] = dict()
        self.update = -1 if reverse else 1
        self.i = len(self.df) - 1 if reverse else 0
        self.scan = len(self.df) - 1
        self.earlier_results: dict[str, deque[int]] = dict()

    def __iter__(self):
        return self

    def __next__(self) -> tuple[np.ndarray, np.float64 | int]:
        if self.i < 0 or self.i >= len(self.df):
            raise StopIteration

        div, date, ht, at, ftr = self.df[self.columns].iloc[self.i]
        while not valid_match_res(ftr):
            print(f"Invalid value of MatchRes enum: {ftr}")

            self.i += self.update

            if self.i < 0 or self.i >= len(self.df):
                raise StopIteration

            div, date, ht, at, ftr = self.df[self.columns].iloc[self.i]
        ftr_e = MatchRes(ftr)

        if self.reverse:
            self.scan = min(self.scan, self.i + self.update)
            for team in (ht, at):
                d = self.team_deque_dict.setdefault(team, deque())
                if d:
                    d.pop()
            self._fill_team_window(ht)
            self._fill_team_window(at)
        else:
            if ht not in self.team_deque_dict:
                self.team_deque_dict[ht] = deque([-1 for _ in range(self.window)])
            if at not in self.team_deque_dict:
                self.team_deque_dict[at] = deque([-1 for _ in range(self.window)])

        res_X = np.array(list(self.team_deque_dict[ht]) + list(self.team_deque_dict[at]))
        res_y = convert_res_val_target(ftr_e)

        if not self.reverse:
            self.team_deque_dict[ht].popleft()
            self.team_deque_dict[ht].append(convert_res_val(True, ftr_e))
            self.team_deque_dict[at].popleft()
            self.team_deque_dict[at].append(convert_res_val(False, ftr_e))

        self.i += self.update

        return res_X, res_y

    def _fill_team_window(self, team: str) -> None:
        """
        Ensures the window deque of `team` in `team_deque_dict` holds exactly `window` entries
        for the current match, built lazily: first moves over results already discovered into
        `earlier_results`, if that is not enough, scans further back through the data
        frame, putting the result of every match encountered into the respective team's
        window deque while it is shorter than `window`, and into `earlier_results` otherwise.
        If the data frame is exhausted first, pads the window deque with -1
        on the left. Same values as the forward deque would hold at that match.

        Parameters:
            team (str): team name
        """
        d = self.team_deque_dict.setdefault(team, deque())
        e = self.earlier_results.setdefault(team, deque())
        while len(d) < self.window:
            if e:
                d.appendleft(e.pop())
            elif self.scan >= 0:
                r = self.scan
                self.scan -= 1
                _, _, ht, at, ftr = self.df[self.columns].iloc[r]
                if not valid_match_res(ftr):
                    continue
                ftr_e = MatchRes(ftr)
                for t, res in ((ht, convert_res_val(True, ftr_e)), (at, convert_res_val(False, ftr_e))):
                    w = self.team_deque_dict.setdefault(t, deque())
                    if len(w) < self.window:
                        w.appendleft(res)
                    else:
                        self.earlier_results.setdefault(t, deque()).appendleft(res)
            else:
                break
        while len(d) < self.window:
            d.appendleft(-1)

def create_windows_train_data(leagues: list[str], seasons: list[int], window: int = 5) -> tuple[np.ndarray, np.ndarray]:
    """
    Creates training data for just last n matches results.

    Parameters:
        leagues (list[str]): what leagues to query.
        seasons (list[int]): what seasons to query.
        window (int): how many last matches to include.

    Returns:
        tuple[np.ndarray, np.ndarray]: train values and targets, values are first n values for window of
            home team, then n values for window of away team, values are:
            -1 did not play - only for windows where there weren't enough previous matches played
            0 team won
            1 draw
            2 team lost
            Targets have values of results of those matches, values are:
            0 home won
            1 draw
            2 away won
    """
    df = fd.download_data(leagues, seasons, MatchesIterator.columns, include_season=False)
    df[Column.DATE] = df[Column.DATE].transform(lambda time: pd.to_datetime(time, format='%d/%m/%Y'))

    res_X, res_y = _build_team_form(df, window)
    return res_X, res_y


def _build_team_form(df: pd.DataFrame, window: int) -> tuple[np.ndarray, np.ndarray]:
    """
    Build training data from specified data frame.

    Parameters:
        df (pd.DataFrame): match data to process
        window (int): number of previous matches to include

    Returns:
        tuple[np.ndarray, np.ndarray]: training data
    """
    X_list = []
    y_list = []

    for X, y in MatchesIterator(df, window, False):
        X_list.append(X)
        y_list.append(y)

    return np.array(X_list), np.array(y_list)


def create_windows_for_fixtures(leagues: list[str], season: int, fixtures: pd.DataFrame,
                                window: int = 5) -> dict[tuple[str,str], tuple[list[int], list[int]]]:
    """
    Creates feature rows for matches that have not been played yet.

    Parameters:
        leagues (list[str]): what leagues need history
        season (int): what season to use for creating the history
        fixtures (pd.DataFrame): DataFrame with at least `Column.HT` and `Column.AT` columns (e.g. upcoming matches).
        window (int): how many last matches per team to include.

    Returns:
        dict[tuple[str, str], tuple[list[int], list[int]]]: data for inference
    """
    columns = [Column.LEAGUE, Column.DATE, Column.HT, Column.AT, Column.FTR]
    df = fd.download_data(leagues, [season], columns, include_season=False, force_download=True)
    df[Column.DATE] = df[Column.DATE].transform(lambda time: pd.to_datetime(time, format='%d/%m/%Y'))

    mati = MatchesIterator(df, window)
    for _ in mati:
        pass

    team_deque_dict = mati.team_deque_dict

    res = {}
    for ht, at in fixtures[[Column.HT, Column.AT]].itertuples(index=False):
        home_form = team_deque_dict.get(ht, deque([-1] * window))
        away_form = team_deque_dict.get(at, deque([-1] * window))
        res[(ht, at)] = (list(home_form), list(away_form))
    return res
