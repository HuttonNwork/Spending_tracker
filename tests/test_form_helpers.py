from decimal import Decimal

import pytest

from controllers.form_helpers import parse_bool, parse_money, parse_optional_int

pytestmark = pytest.mark.no_db


@pytest.mark.parametrize("value, expected", [("true", True), ("True", True), ("false", False), ("", False)])
def test_parse_bool(value, expected):
    assert parse_bool(value) is expected


@pytest.mark.parametrize("value, expected", [("3", 3), ("", None), (None, None), ("abc", None)])
def test_parse_optional_int(value, expected):
    assert parse_optional_int(value) == expected


@pytest.mark.parametrize("value, expected", [("12.50", Decimal("12.50")), ("0", Decimal("0")), ("  7 ", Decimal("7"))])
def test_parse_money_accepts_valid_amounts(value, expected):
    assert parse_money(value) == expected


@pytest.mark.parametrize("value", ["", "abc", "-1", "1.234", "NaN", "Infinity"])
def test_parse_money_rejects_invalid_amounts(value):
    assert parse_money(value) is None
