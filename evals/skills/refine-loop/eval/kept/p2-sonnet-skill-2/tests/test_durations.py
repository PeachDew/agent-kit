from durations import parse_duration


def test_seconds():
    assert parse_duration("90s") == 90


def test_minutes():
    assert parse_duration("2m") == 120


import pytest


@pytest.mark.parametrize("text, expected", [
    ("1d", 86400),
    ("1h30m", 5400),
    ("1d2h3m4s", 93784),
    ("1h 30m", 5400),
    ("  90s ", 90),
    ("1H30M", 5400),
    ("90", 90),
    ("0s", 0),
])
def test_valid(text, expected):
    assert parse_duration(text) == expected


@pytest.mark.parametrize("text", [
    "", "   ", "5w", "1h1h", "30m1h", "h", "-5s", "1.5h", "90 30s", "1h30", "1h-5s",
])
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_duration(text)
