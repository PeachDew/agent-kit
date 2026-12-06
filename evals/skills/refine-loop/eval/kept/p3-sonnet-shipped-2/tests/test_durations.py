import pytest

from durations import parse_duration


def test_seconds():
    assert parse_duration("90s") == 90


def test_minutes():
    assert parse_duration("2m") == 120


@pytest.mark.parametrize(
    "text, expected",
    [
        ("1d", 86400),
        ("3h", 10800),
        ("0s", 0),
        ("1h30m", 5400),
        ("1d2h3m4s", 93784),
        ("1h 30m", 5400),
        ("  1h   30m  ", 5400),
        ("1H30M", 5400),
        ("1D2h3M4S", 93784),
        ("90", 90),
        (" 90 ", 90),
        ("0", 0),
        ("1h4s", 3604),
        ("007s", 7),
    ],
)
def test_valid(text, expected):
    assert parse_duration(text) == expected


@pytest.mark.parametrize(
    "text",
    ["", "   ", "5w", "1h1h", "30m1h", "h", "-5s", "1.5h", "-5", "1.5",
     "90 30s", "30s90", "1h x", "1h-5m", "1h+5m", "+5s", "5 s5s", "1h,30m", "s5"],
)
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_duration(text)
