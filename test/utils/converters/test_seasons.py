import pytest

from utils.converters import seasons


class TestApiNinjasToFootballData:
    @pytest.mark.parametrize("api_season,fd_code", [
        (2025, 2526),
        (2026, 2627),
        (2024, 2425),
        (2020, 2021),
    ])
    def test_conversion(self, api_season, fd_code):
        assert seasons.api_ninjas_to_football_data(api_season) == fd_code


class TestIsValidFootballDataSeason:
    @pytest.mark.parametrize("code,expected", [
        (2526, True),
        (2627, True),
        (2324, True),
        (2525, False),
        (2500, False),
        (2530, False),
        (9900, False),
        (0, False),
        (100, False),
    ])
    def test_validity(self, code, expected):
        assert seasons.is_valid_football_data_season(code) is expected

    def test_converted_seasons_are_valid(self):
        for year in (2020, 2021, 2025, 2026):
            assert seasons.is_valid_football_data_season(seasons.api_ninjas_to_football_data(year))
