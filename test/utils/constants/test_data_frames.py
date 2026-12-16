import pytest

from utils.constants.data_frames import Column, valid_column


class TestValidColumn:
    def test_all_members_valid(self):
        for member in Column:
            assert valid_column(member)
            assert valid_column(str(member))

    @pytest.mark.parametrize("col", ["Div", "HomeTeam", "FTR", "predicted", "Result"])
    def test_known_strings(self, col):
        assert valid_column(col)

    @pytest.mark.parametrize("col", ["nope", "", "homeTeam", "FTR "])
    def test_invalid(self, col):
        assert not valid_column(col)
