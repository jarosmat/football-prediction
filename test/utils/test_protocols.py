from utils.protocols import Stringable


class CustomStringable:
    def __str__(self):
        return "custom"


def test_str_satisfies_protocol():
    assert isinstance("hello", Stringable)


def test_custom_object_satisfies_protocol():
    obj = CustomStringable()
    assert isinstance(obj, Stringable)
    assert str(obj) == "custom"
