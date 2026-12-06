import pytest

from durations import parse_duration


def test_seconds():
    assert parse_duration("90s") == 90


def test_minutes():
    assert parse_duration("2m") == 120


def test_hours_days():
    assert parse_duration("1h") == 3600
    assert parse_duration("1d") == 86400


def test_combined():
    assert parse_duration("1h30m") == 5400
    assert parse_duration("1d2h3m4s") == 93784


def test_spaces():
    assert parse_duration("1h 30m") == 5400
    assert parse_duration("  1h30m  ") == 5400


def test_case_insensitive():
    assert parse_duration("1H30M") == 5400


def test_bare_number():
    assert parse_duration("90") == 90
    assert parse_duration(" 90 ") == 90
    assert parse_duration("0") == 0


@pytest.mark.parametrize(
    "text",
    ["", "   ", "5w", "1h1h", "30m1h", "h", "-5s", "1.5h", "90 5s", "5s90", "1h x"],
)
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_duration(text)
