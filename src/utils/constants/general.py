from enum import StrEnum

class MatchRes(StrEnum):
    HWIN = 'H'
    DRAW = 'D'
    AWIN = 'A'


def convert_res_val(home: bool, res: MatchRes) -> int:
    """
    Parameters:
        home (bool): whether the team was playing home
        res (Literal['H', 'D', 'A']): literal from football-data.co.uk specifying who won

    Returns:
        int: 0 the team won, 1 draw, 2 the team lost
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


def convert_res_val_target(res: MatchRes) -> int:
    """
    Parameters:
        res (Literal[HWIN, DRAW, AWIN]): result of a match

    Returns:
        int: 0 if home won, 1 if drawn, 2 if away won
    """
    match res:
        case MatchRes.HWIN:
            return 0
        case MatchRes.DRAW:
            return 1
        case MatchRes.AWIN:
            return 2
