import argparse

import numpy as np
import pandas as pd
from pathlib import Path
import os

import sklearn

from data_source.source_upcoming_matches import get_matches_played_today
from utils.converters import leagues, teams
from datetime import date
from utils.constants.general import MatchRes, convert_res_val_target, valid_match_res
from utils.constants.data_frames import Column


def dataframe_to_markdown(df: pd.DataFrame) -> list[str]:
    """
    Serializes a DataFrame as a GitHub-flavored Markdown table.

    Args:
        df (pd.DataFrame): DataFrame to serialize.

    Returns:
        str: Markdown table.
    """
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + " --- |" * len(cols)]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join("" if pd.isna(value) else str(value) for value in row) + " |")
    return lines

def markdown_to_dataframe(markdown: str, accuracy: int) -> pd.DataFrame:
    """
    Converts a multiline string containing Markdown table into DataFrame.

    Args:
        markdown (str): Multiline string containing Markdown table.
        accuracy (int): Number of decimal places to display for match result probabilities.

    Returns:
        pd.DataFrame: Resulting DataFrame
    """
    lines = markdown.strip('\n').split('\n')
    header_vals = lines[0].strip('|').split('|')
    header = list(map(str.strip, header_vals))

    data = []
    for line in lines[2:]:
        if not line:
            break

        col_vals = line.strip('|').split('|')
        cols = list(map(str.strip, col_vals))

        row = dict(zip(header, cols))
        data.append(row)


    df = pd.DataFrame(data).round(accuracy)

    return df





def update_predictions_md(path: Path, day: str, predictions: pd.DataFrame, accuracy: int, api_key: str):
    """
    Writes predictions for a day into the Markdown file.

    Creates the file if it does not exist. Otherwise, replaces the section for
    `day` if one is present and keeps all other sections.

    Args:
        path (Path): Markdown file to update.
        day (str): Day the predictions are for, in ISO format (YYYY-MM-DD).
        predictions (pd.DataFrame): Predictions for the day.
        accuracy (int): Number of decimal places to display for match result probabilities.
        api_key (str): API Ninjas API key.
    """

    sections: dict[str, list[str]] = {}
    preamble: list[str] = []
    if path.exists():
        current: str | None = None
        for line in path.read_text().splitlines():
            if line.startswith("## "):
                current = line[3:].strip()
                if current is not None:
                    sections[current] = []
            elif current is not None:
                sections[current].append(line)

    preamble = ["# Prediction results", "", "Automatically generated after inference run.", ""]

    dfs: dict[str, pd.DataFrame] = {}

    for d, section in sections.items():
        dfs[d] = markdown_to_dataframe('\n'.join(section), accuracy)

    if day not in dfs:
        dfs[day] = predictions.round(accuracy)

    api_leagues = list(leagues.TO_FOOTBALL_DATA.keys())

    for d, frame in dfs.items():
        if d == day:
            continue
        if Column.RESULT in frame.columns:
            missing = (frame[Column.RESULT] == "Unknown") | frame[Column.RESULT].isna()
            if not missing.any():
                continue
        matches = get_matches_played_today(api_key, api_leagues, date.fromisoformat(d))
        results: dict[str, str] = {}
        for league_matches in matches.values():
            for match in league_matches:
                home_team = teams.to_football_data(match.get("home_team").get("name"))
                try:
                    home_score = int(match.get("home_score"))
                    away_score = int(match.get("away_score"))
                    if home_score < away_score:
                        res = MatchRes.AWIN
                    elif home_score > away_score:
                        res = MatchRes.HWIN
                    else:
                        res = MatchRes.DRAW
                except (TypeError, ValueError):
                    results[home_team] = "Unknown"
                    continue
                results[home_team] = res

        if Column.RESULT in frame.columns:
            mask = (frame[Column.RESULT] == "Unknown") | frame[Column.RESULT].isna()
            frame.loc[mask, Column.RESULT] = [results.get(home, "Unknown")
                                              for home in frame.loc[mask, Column.HT]]
        else:
            col_vals = [results.get(home, "Unknown") for home in frame[Column.HT]]
            frame.insert(len(frame.columns), Column.RESULT, col_vals)

    pred_proba = []
    true = []

    for d, frame in dfs.items():
        if Column.RESULT in frame.columns:
            for r, p_home, p_draw, p_away in zip(frame[Column.RESULT].to_numpy() , frame[Column.PH].to_numpy(dtype=np.float64) , frame[Column.PD].to_numpy(dtype=np.float64),frame[Column.PA].to_numpy(dtype=np.float64)):
                if valid_match_res(r) :
                    enum_val = MatchRes(r)
                    true.append(convert_res_val_target(enum_val))
                    distr = [p_home, p_draw, p_away]
                    pred_proba.append(distr)
                else:
                    print(f"Invalid value of MatchRes enum: {r}")

    if pred_proba and true:
        log_los = sklearn.metrics.log_loss(true, pred_proba, labels=[convert_res_val_target(res) for res in MatchRes])

        preamble.append(f"Current log loss: {log_los}")
        preamble.append("")






    body = "\n\n".join(f"## {d}\n\n" + "\n".join(dataframe_to_markdown(frame)).strip("\n")
                   for d, frame in sorted(dfs.items(), reverse=True))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(preamble).rstrip() + "\n\n" + body + "\n")

def parse_args() -> argparse.Namespace:
    """
    Parse the CLI args.

    Returns:
        argparse.Namespace: Parsed CLI args.

    """
    p = argparse.ArgumentParser(description="Append predictions from a file to end of specified Markdown file.")
    p.add_argument("--predictions", type=Path, default=Path("predictions.csv"),
                   help="CSV file to write predictions to.")
    p.add_argument("--dest", type=Path, default=Path("docs/Predictions.md"),
                   help="Markdown file to write the predictions table to.")
    p.add_argument("--accuracy", type=int, default=8,
                   help="Number of decimal places to display for match result probabilities.")
    p.add_argument("--api-key", default=os.environ.get("API_NINJAS_KEY"),
                   help="API Ninjas key (or set the API_NINJAS_KEY env var).")
    return p.parse_args()



def main(args: argparse.Namespace):
    try:
        df = pd.read_csv(args.predictions)
    except FileNotFoundError:
        raise SystemExit("Prediction results file not found.")

    if not isinstance(df, pd.DataFrame):
       raise SystemExit("Valid CSV file needed.")

    day = str(df[Column.DATE].iloc[0])
    update_predictions_md(args.dest, day, df, args.accuracy, args.api_key)
    print(f"predictions for {day} written to {args.dest}")

if __name__ == "__main__":
    main(parse_args())


