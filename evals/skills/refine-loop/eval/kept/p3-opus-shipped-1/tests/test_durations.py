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
        ("2h", 7200),
        ("0s", 0),
        ("1h30m", 5400),
        ("1d2h3m4s", 93784),
        ("1d4s", 86404),
        ("1h 30m", 5400),
        ("1d 2h  3m 4s", 93784),
        ("  1h30m  ", 5400),
        ("1H30M", 5400),
        ("1D2h3M4S", 93784),
        ("90", 90),
        (" 90 ", 90),
        ("0", 0),
    ],
)
def test_valid(text, expected):
    assert parse_duration(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "",
        "   ",
        "5w",
        "1h1h",
        "1h 1H",
        "30m1h",
        "1s1d",
        "h",
        "1hm",
        "-5s",
        "-5",
        "1.5h",
        "1.5",
        "+5s",
        "90 1h",
        "1h90",
        "1h 30",
        "1 h",
        "1h,30m",
        "1h-30m",
        "x1h",
        "1h x",
        "1h\n30m",
        "١h",
    ],
)
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_duration(text)
