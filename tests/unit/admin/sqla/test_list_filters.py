import pytest

from flask_exts.admin.sqla.filter.filters import (
    FloatInListFilter,
    FloatNotInListFilter,
    IntInListFilter,
    IntNotInListFilter,
)


def test_int_in_list_coerces_to_int():
    """The int type mixin's clean() wins over the generic in-list parser."""
    f = IntInListFilter(int, "id", "Id")
    assert f.clean("1, 2,3") == [1, 2, 3]


def test_int_in_list_rejects_non_numeric():
    f = IntInListFilter(int, "id", "Id")
    assert f.validate("1,abc") is False
    with pytest.raises(ValueError):
        f.clean("1,abc")


def test_int_not_in_list_coerces_to_int():
    f = IntNotInListFilter(int, "id", "Id")
    assert f.clean("4,5") == [4, 5]


def test_float_in_list_coerces_to_float():
    f = FloatInListFilter(float, "x", "X")
    assert f.clean("1.5,2") == [1.5, 2.0]


def test_float_not_in_list_rejects_non_numeric():
    f = FloatNotInListFilter(float, "x", "X")
    assert f.validate("nope") is False
