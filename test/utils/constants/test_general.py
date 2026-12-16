import pytest

from utils.constants.general import (
    MatchRes,
    convert_res_val,
    convert_res_val_target,
    convert_target_res_val,
    valid_match_res,
)


class TestValidMatchRes:
    @pytest.mark.parametrize("res", ["H", "D", "A", MatchRes.HWIN, MatchRes.DRAW, MatchRes.AWIN])
    def test_valid(self, res):
        assert valid_match_res(res)
        assert valid_match_res(str(res))

    @pytest.mark.parametrize("res", ["X", "h", "d", "", "HWIN"])
    def test_invalid(self, res):
        assert not valid_match_res(res)
        assert not valid_match_res(str(res))


class TestConvertResVal:
    @pytest.mark.parametrize("home,res,expected", [
        (True, MatchRes.HWIN, 0),
        (True, MatchRes.DRAW, 1),
        (True, MatchRes.AWIN, 2),
        (False, MatchRes.HWIN, 2),
        (False, MatchRes.DRAW, 1),
        (False, MatchRes.AWIN, 0),
    ])
    def test_values(self, home, res, expected):
        assert convert_res_val(home, res) == expected

    @pytest.mark.parametrize("home", [True, False])
    def test_invalid_raises(self, home):
        with pytest.raises(ValueError):
            convert_res_val(home, "X")


class TestConvertResValTarget:
    @pytest.mark.parametrize("res,expected", [
        (MatchRes.HWIN, 0),
        (MatchRes.DRAW, 1),
        (MatchRes.AWIN, 2),
    ])
    def test_values(self, res, expected):
        assert convert_res_val_target(res) == expected

    def test_invalid_raises(self):
        with pytest.raises(ValueError):
            convert_res_val_target("X")


class TestConvertTargetResVal:
    @pytest.mark.parametrize("target,expected", [
        (0, MatchRes.HWIN),
        (1, MatchRes.DRAW),
        (2, MatchRes.AWIN),
    ])
    def test_values(self, target, expected):
        assert convert_target_res_val(target) == expected

    @pytest.mark.parametrize("target", [-1, 3, 100])
    def test_invalid_raises(self, target):
        with pytest.raises(ValueError):
            convert_target_res_val(target)


class TestRoundTrip:
    def test_target_roundtrip(self):
        for res in MatchRes:
            assert convert_target_res_val(convert_res_val_target(res)) == res
