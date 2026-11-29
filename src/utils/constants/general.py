from enum import StrEnum


class MatchRes(StrEnum):
    """
    Enum for representing match result, uses same values as football-data.co.uk

    Attributes:
          HWIN: Home team won
          DRAW: Draw
          AWIN: Away team won
    """
    HWIN = 'H'
    DRAW = 'D'
    AWIN = 'A'

def valid_match_res(res: str) -> bool:
    """
    Checks whether `str` value is valid MatchRes representation

    Parameters:
        res (str): value to check

    Returns:
        bool: True if the representation is valid, False otherwise
    """
    try:
        MatchRes(res)
        return True
    except ValueError:
        return False


def convert_res_val(home: bool, res: MatchRes) -> int:
    """
    Parameters:
        home (bool): whether the team was playing home
        res (MatchRes): Match result enum

    Returns:
        int: 0 the team won, 1 draw, 2 the team lost

    Raises:
        ValueError: If invalid value that cant be converted was passed
    """

    if res == MatchRes.DRAW:
        return 1
    if home:
        match res:
            case MatchRes.HWIN:
                return 0
            case MatchRes.AWIN:
                return 2
    match res:
        case MatchRes.HWIN:
            return 2
        case MatchRes.AWIN:
            return 0

    raise ValueError


def convert_res_val_target(res: MatchRes) -> int:
    """
    Parameters:
        res (MatchRes): Match result enum

    Returns:
        int: 0 if home won, 1 if drawn, 2 if away won


    Raises:
        ValueError: If invalid value that cant be converted was passed
    """
    match res:
        case MatchRes.HWIN:
            return 0
        case MatchRes.DRAW:
            return 1
        case MatchRes.AWIN:
            return 2

    raise ValueError


def convert_target_res_val(target: int) -> MatchRes:
    """

    Parameters:
        target (int): Integer representation of match result

    Returns:
        MatchRes: `MatchRes` enum conversion of `int` representation, for 0 `HWIN`, for 1 `DRAW` for 2 `AWIN`

    Raises:
        ValueError: If invalid value that cant be converted was passed
    """
    match target:
        case 0:
            return MatchRes.HWIN
        case 1:
            return MatchRes.DRAW
        case 2:
            return MatchRes.AWIN

    raise ValueError
