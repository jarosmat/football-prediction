"""
Translation layer between league name conventions:
- API-Ninjas
- football-data.co.uk
"""

TO_FOOTBALL_DATA: dict[str, str] = {
    "epl": "E0",
    "bundesliga": "D1",
    "laliga": "SP1",
    "seriea": "I1",
    "ligue1": "F1"
}

TO_API_NINJAS: dict[str, str] = {v: k for k, v in TO_FOOTBALL_DATA.items()}


def is_valid(name: str) -> bool:
    """
    Checks whether a league code valid in any convention.

    Args:
        name (str): league code in API-Ninjas or football-data.co.uk convention.

    Returns:
        bool: True if the code is a known league in either convention, False otherwise.
    """

    return name in TO_FOOTBALL_DATA or name in TO_API_NINJAS


def to_football_data(name: str) -> str:
    """
    Translate an API-Ninjas league name to the football-data.co.uk convention.

    Args:
        name (str): API Ninjas league name.

    Returns:
        str: football-data.co.uk league name
    """

    return TO_FOOTBALL_DATA.get(name, name)


def to_api_ninjas(name: str) -> str:
    """
    Translate a football-data.co.uk league name to the API-Ninjas convention.

    Args:
        name (str): football-data.co.uk league name.

    Returns:
        str: API Ninjas league name
    """

    return TO_API_NINJAS.get(name, name)
