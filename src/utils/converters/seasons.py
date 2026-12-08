"""
Translation layer between season conventions:
- football-data.co.uk (used everywhere)
- API-Ninjas used to get current season
"""

def api_ninjas_to_football_data(season: int) -> int:
    """
    Translate an API-Ninjas season to the football-data.co.uk season convention.

    Args:
        season (int): API Ninjas season, the start year, e.g. 2026 for 2026-27.

    Returns:
        int: football-data.co.uk season code, e.g. 2627.
    """

    year_digit = season % 100
    return year_digit * 100 + (year_digit + 1)


def is_valid_football_data_season(code: int) -> bool:
    """
    Checks whether a value is a valid football-data.co.uk season code.

    A valid code is 4 digits YY(YY+1) (e.g. 2526).

    Args:
        code (object): value to check.

    Returns:
        bool: True if the value is a valid season code, False otherwise.
    """

    end_year = code % 100
    start_year = (code - end_year) / 100
    return (start_year + 1) == end_year

