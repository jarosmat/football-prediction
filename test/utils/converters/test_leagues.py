import pytest

from utils.converters import leagues


class TestIsValid:
    @pytest.mark.parametrize("name,expected", [
        ("epl", True),
        ("bundesliga", True),
        ("laliga", True),
        ("seriea", True),
        ("ligue1", True),
        ("E0", True),
        ("D1", True),
        ("SP1", True),
        ("I1", True),
        ("F1", True),
        ("E1", False),
        ("d1", False),
        ("", False),
        ("xxx", False),
    ])
    def test_validity(self, name, expected):
        assert leagues.is_valid(name) is expected


class TestConversions:
    @pytest.mark.parametrize("api_name,fd_name", [
        ("epl", "E0"),
        ("bundesliga", "D1"),
        ("laliga", "SP1"),
        ("seriea", "I1"),
        ("ligue1", "F1"),
    ])
    def test_to_football_data(self, api_name, fd_name):
        assert leagues.to_football_data(api_name) == fd_name

    @pytest.mark.parametrize("fd_name,api_name", [
        ("E0", "epl"),
        ("D1", "bundesliga"),
        ("SP1", "laliga"),
        ("I1", "seriea"),
        ("F1", "ligue1"),
    ])
    def test_to_api_ninjas(self, fd_name, api_name):
        assert leagues.to_api_ninjas(fd_name) == api_name

    def test_unknown_passes_through(self):
        assert leagues.to_football_data("E9") == "E9"
        assert leagues.to_api_ninjas("epl2") == "epl2"

    def test_roundtrip(self):
        for api_name in leagues.TO_FOOTBALL_DATA:
            assert leagues.to_api_ninjas(leagues.to_football_data(api_name)) == api_name
