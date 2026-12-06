import pytest

from durations import parse_duration


def test_seconds():
    assert parse_duration("90s") == 90


def test_minutes():
    assert parse_duration("2m") == 120


@pytest.mark.parametrize(
    "text, seconds",
    [
        ("1d", 86400),
        ("1h30m", 5400),
        ("1d2h3m4s", 93784),
        ("1h 30m", 5400),
        ("  1h30m  ", 5400),
        ("1H30M", 5400),
        ("90", 90),
        ("0s", 0),
    ],
)
def test_valid(text, seconds):
    assert parse_duration(text) == seconds


@pytest.mark.parametrize(
    "text",
    ["", "   ", "5w", "1h1h", "30m1h", "h", "-5s", "1.5h", "1h30", "30 1h", "1h x", "٣s"],
)
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_duration(text)
