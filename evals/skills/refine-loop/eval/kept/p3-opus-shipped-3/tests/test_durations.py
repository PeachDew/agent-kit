from durations import parse_duration


def test_seconds():
    assert parse_duration("90s") == 90


def test_minutes():
    assert parse_duration("2m") == 120


import pytest


@pytest.mark.parametrize("text, expected", [
    ("1d", 86400),
    ("5h", 18000),
    ("0s", 0),
    ("1h30m", 5400),
    ("1d2h3m4s", 93784),
    ("1d4s", 86404),
    ("1h 30m", 5400),
    ("  1h30m  ", 5400),
    ("1H30M", 5400),
    ("90", 90),
    (" 90 ", 90),
])
def test_valid(text, expected):
    assert parse_duration(text) == expected


@pytest.mark.parametrize("text", [
    "",          # empty
    "   ",       # only spaces
    "5w",        # unknown unit
    "1h1h",      # unit used twice
    "30m1h",     # units out of order
    "h",         # unit with no number
    "1hm",       # second unit with no number
    "-5s",       # negative
    "-5",        # negative bare number
    "1.5h",      # fractional
    "1.5",       # fractional bare number
    "1h30",      # bare number combined with units
    "30 1h",     # bare number combined with units
])
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_duration(text)
