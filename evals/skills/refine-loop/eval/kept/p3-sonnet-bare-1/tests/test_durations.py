import pytest

from durations import parse_duration


def test_seconds():
    assert parse_duration("90s") == 90


def test_minutes():
    assert parse_duration("2m") == 120


def test_combined_spaced_case_insensitive():
    assert parse_duration("1d2h3m4s") == 93784
    assert parse_duration("  1H 30m ") == 5400


def test_bare_number_is_seconds():
    assert parse_duration("90") == 90


@pytest.mark.parametrize(
    "text", ["", "  ", "5w", "1h1h", "30m1h", "h", "-5s", "1.5h", "1h30"]
)
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_duration(text)
