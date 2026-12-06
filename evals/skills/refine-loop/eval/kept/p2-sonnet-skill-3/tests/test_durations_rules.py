import pytest

from durations import parse_duration


@pytest.mark.parametrize("text, seconds", [
    ("90s", 90), ("2m", 120), ("1d", 86400), ("3h", 10800), ("0s", 0),
    ("1h30m", 5400), ("1d2h3m4s", 93784), ("1h 30m", 5400),
    ("  1h30m  ", 5400), ("1H30M", 5400), ("90", 90), ("0", 0),
    ("1d 4s", 86404), ("120m", 7200),
])
def test_valid(text, seconds):
    assert parse_duration(text) == seconds


@pytest.mark.parametrize("text", [
    "", "   ", "5w", "1h1h", "30m1h", "h", "-5s", "1.5h", "1h 30", "30 1h",
    "1h30", "1 h", "1h-5m", "5 w", "1h,30m", "1hh",
])
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_duration(text)
