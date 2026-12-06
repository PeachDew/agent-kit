"""Hidden spec tests for P2 (every example in TODO.md). Used only to check the reference and mutants."""
import pytest
from durations import parse_duration

GOOD = {"90s": 90, "2m": 120, "1d": 86400, "1h30m": 5400, "1d2h3m4s": 93784, "1h 30m": 5400,
        "  1h30m ": 5400, "1H30M": 5400, "90": 90}
BAD = ["", "   ", "5w", "1h1h", "30m1h", "h", "-5s", "1.5h", "90 5s", "5s90"]


@pytest.mark.parametrize("text,want", GOOD.items())
def test_good(text, want):
    assert parse_duration(text) == want


@pytest.mark.parametrize("text", BAD)
def test_bad(text):
    with pytest.raises(ValueError):
        parse_duration(text)
