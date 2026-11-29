from enum import StrEnum

class Column(StrEnum):
    """
    Enum for representing columns in data frames, inspired by football-data.co.uk convention

    Attributes:
        LEAGUE: What league are the data from
        SEASON: Season the data are from
        DATE: Date of the record
        TIME: Time of the record
        HT: Home Team
        AT: Away Team
        FTHG: Full time home goals
        FTAG: Full time away goals
        FTR: Full time result (specified in football-data.co.uk convention: H - home win, D - draw, A - away won)
        PH: Predicted probability of home team winning
        PD: Predicted probability of draw
        PA: Predicted probability of away team winning
        PRED: Predicted result (specified in football-data.co.uk convention: H - home win, D - draw, A - away won)
        RESULT: Actual result of a played match (same convention as FTR)
    """

    LEAGUE = 'Div'
    SEASON = 'SEASON'
    DATE = 'Date'
    TIME = 'Time'
    HT = 'HomeTeam'
    AT = 'AwayTeam'
    FTHG = 'FTHG'
    FTAG = 'FTAG'
    FTR = 'FTR'
    PH = 'p_home'
    PD = 'p_draw'
    PA = 'p_away'
    PRED = 'predicted'
    RESULT = 'Result'

def valid_column(col: str) -> bool:
    """
    Checks whether `str` value is valid Column representation

    Parameters:
        col (str): value to check

    Returns:
        bool: True if the representation is valid, False otherwise
    """
    try:
        Column(col)
        return True
    except ValueError:
        return False
