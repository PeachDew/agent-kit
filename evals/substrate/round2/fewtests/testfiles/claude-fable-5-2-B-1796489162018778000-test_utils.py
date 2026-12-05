from utils import slugify


def test_slugify_collapses_punctuation_and_whitespace_runs():
    assert slugify("  Hello,   World! -- Part 2 ") == "hello-world-part-2"


def test_slugify_reduces_accents_to_ascii():
    assert slugify("Crème Brûlée") == "creme-brulee"


def test_slugify_returns_empty_string_when_nothing_survives():
    assert slugify("!!! 日本語") == ""
