import pytest

from utils.converters import teams


class TestToFootballData:
    @pytest.mark.parametrize("api_name,fd_name", [
        ("Arsenal", "Arsenal"),
        ("Manchester City", "Man City"),
        ("Manchester United", "Man United"),
        ("Brighton & Hove Albion", "Brighton"),
        ("Nottingham Forest", "Nott'm Forest"),
        ("Tottenham Hotspur", "Tottenham"),
        ("Bayern Munich", "Bayern Munich"),
        ("Borussia Mönchengladbach", "M'gladbach"),
        ("Eintracht Frankfurt", "Ein Frankfurt"),
        ("Paris Saint-Germain", "Paris SG"),
        ("AC Milan", "Milan"),
        ("Internazionale", "Inter"),
        ("Atlético Madrid", "Ath Madrid"),
        ("Alavés", "Alaves"),
        ("Athletic Club", "Ath Bilbao"),
        ("Real Betis", "Betis"),
    ])
    def test_known_names(self, api_name, fd_name):
        assert teams.to_football_data(api_name) == fd_name

    def test_unknown_name_passes_through(self):
        assert teams.to_football_data("Unknown FC") == "Unknown FC"

    def test_football_data_name_passes_through(self):
        assert teams.to_football_data("Man City") == "Man City"

    def test_every_mapping_entry(self):
        for api_name, fd_name in teams.TO_FOOTBALL_DATA.items():
            assert teams.to_football_data(api_name) == fd_name


class TestToApiNinjas:
    @pytest.mark.parametrize("fd_name,api_name", [
        ("Man City", "Manchester City"),
        ("Man United", "Manchester United"),
        ("Nott'm Forest", "Nottingham Forest"),
        ("Paris SG", "Paris Saint-Germain"),
        ("Milan", "AC Milan"),
        ("Inter", "Internazionale"),
        ("Ath Madrid", "Atlético Madrid"),
        ("Alaves", "Alavés"),
        ("Ath Bilbao", "Athletic Club"),
    ])
    def test_known_names(self, fd_name, api_name):
        assert teams.to_api_ninjas(fd_name) == api_name

    def test_unknown_name_passes_through(self):
        assert teams.to_api_ninjas("Unknown FC") == "Unknown FC"

    def test_reverse_mapping_is_complete(self):
        assert len(teams.TO_API_NINJAS) == len(teams.TO_FOOTBALL_DATA)


class TestRoundTrip:
    def test_roundtrip_for_all_entries(self):
        for api_name in teams.TO_FOOTBALL_DATA:
            assert teams.to_api_ninjas(teams.to_football_data(api_name)) == api_name
