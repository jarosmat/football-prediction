"""
Translation layer between club name conventions:
- API-Ninjas
- football-data.co.uk
"""

TO_FOOTBALL_DATA_EPL: dict[str, str] = {
    "AFC Bournemouth": "Bournemouth",
    "Arsenal": "Arsenal",
    "Aston Villa": "Aston Villa",
    "Brentford": "Brentford",
    "Brighton & Hove Albion": "Brighton",
    "Chelsea": "Chelsea",
    "Coventry City": "Coventry",
    "Crystal Palace": "Crystal Palace",
    "Everton": "Everton",
    "Fulham": "Fulham",
    "Hull City": "Hull",
    "Ipswich Town": "Ipswich",
    "Leeds United": "Leeds",
    "Liverpool": "Liverpool",
    "Manchester City": "Man City",
    "Manchester United": "Man United",
    "Newcastle United": "Newcastle",
    "Nottingham Forest": "Nott'm Forest",
    "Sunderland": "Sunderland",
    "Tottenham Hotspur": "Tottenham",
}

TO_FOOTBALL_DATA_BUNDESLIGA: dict[str, str] = {
    "1. FC Union Berlin": "Union Berlin",
    "Bayer Leverkusen": "Leverkusen",
    "Bayern Munich": "Bayern Munich",
    "Borussia Dortmund": "Dortmund",
    "Borussia Mönchengladbach": "M'gladbach",
    "Eintracht Frankfurt": "Ein Frankfurt",
    "FC Augsburg": "Augsburg",
    "FC Cologne": "FC Koln",
    "Hamburg SV": "Hamburg",
    "Mainz": "Mainz",
    "RB Leipzig": "RB Leipzig",
    "SC Freiburg": "Freiburg",
    "SC Paderborn 07": "Paderborn",
    "Schalke 04": "Schalke 04",
    "SV Elversberg": "Elversberg",
    "TSG Hoffenheim": "Hoffenheim",
    "VfB Stuttgart": "Stuttgart",
    "Werder Bremen": "Werder Bremen",
}

TO_FOOTBALL_DATA_LIGUE1: dict[str, str] = {
    "AJ Auxerre": "Auxerre",
    "Angers": "Angers",
    "AS Monaco": "Monaco",
    "Brest": "Brest",
    "Le Havre AC": "Le Havre",
    "Le Mans": "Le Mans",
    "Lens": "Lens",
    "Lille": "Lille",
    "Lorient": "Lorient",
    "Lyon": "Lyon",
    "Marseille": "Marseille",
    "Nice": "Nice",
    "Paris FC": "Paris FC",
    "Paris Saint-Germain": "Paris SG",
    "Stade Rennais": "Rennes",
    "Strasbourg": "Strasbourg",
    "Toulouse": "Toulouse",
    "Troyes": "Troyes",
}

TO_FOOTBALL_DATA_SERIEA: dict[str, str] = {
    "AC Milan": "Milan",
    "AS Roma": "Roma",
    "Atalanta": "Atalanta",
    "Bologna": "Bologna",
    "Cagliari": "Cagliari",
    "Como": "Como",
    "Fiorentina": "Fiorentina",
    "Frosinone": "Frosinone",
    "Genoa": "Genoa",
    "Internazionale": "Inter",
    "Juventus": "Juventus",
    "Lazio": "Lazio",
    "Lecce": "Lecce",
    "Monza": "Monza",
    "Napoli": "Napoli",
    "Parma": "Parma",
    "Sassuolo": "Sassuolo",
    "Torino": "Torino",
    "Udinese": "Udinese",
    "Venezia": "Venezia",
}

TO_FOOTBALL_DATA_LALIGA: dict[str, str] = {
    "Alavés": "Alaves",
    "Athletic Club": "Ath Bilbao",
    "Atlético Madrid": "Ath Madrid",
    "Barcelona": "Barcelona",
    "Celta Vigo": "Celta",
    "Deportivo": "La Coruna",
    "Elche": "Elche",
    "Espanyol": "Espanol",
    "Getafe": "Getafe",
    "Levante": "Levante",
    "Málaga": "Malaga",
    "Osasuna": "Osasuna",
    "Racing Santander": "Santander",
    "Rayo Vallecano": "Vallecano",
    "Real Betis": "Betis",
    "Real Madrid": "Real Madrid",
    "Real Sociedad": "Sociedad",
    "Sevilla": "Sevilla",
    "Valencia": "Valencia",
    "Villarreal": "Villarreal",
}

TO_FOOTBALL_DATA: dict[str, str] = (TO_FOOTBALL_DATA_EPL
                                    | TO_FOOTBALL_DATA_BUNDESLIGA
                                    | TO_FOOTBALL_DATA_LIGUE1
                                    | TO_FOOTBALL_DATA_SERIEA
                                    | TO_FOOTBALL_DATA_LALIGA)

TO_API_NINJAS: dict[str, str] = {v: k for k, v in TO_FOOTBALL_DATA.items()}


def to_football_data(name: str) -> str:
    """
    Translate an API-Ninjas club name to the football-data.co.uk convention.

    Args:
        name (str): API Ninjas club name.

    Returns:
        str: football-data.co.uk club name
    """

    return TO_FOOTBALL_DATA.get(name, name)


def to_api_ninjas(name: str) -> str:
    """
    Translate a football-data.co.uk club name to the API-Ninjas convention.

    Args:
        name (str): football-data.co.uk club name.

    Returns:
        str: API Ninjas club name
    """

    return TO_API_NINJAS.get(name, name)
