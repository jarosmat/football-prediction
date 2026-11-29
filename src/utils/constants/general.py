from enum import StrEnum


class MatchRes(StrEnum):
    HWIN = 'H'
    DRAW = 'D'
    AWIN = 'A'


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