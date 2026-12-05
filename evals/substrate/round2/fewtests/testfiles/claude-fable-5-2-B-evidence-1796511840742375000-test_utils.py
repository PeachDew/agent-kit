from utils import slugify


def test_slugify_collapses_punctuation_and_whitespace_runs():
    assert slugify("  Hello,   World! -- Again ") == "hello-world-again"


def test_slugify_strips_accents():
    assert slugify("Crème Brûlée") == "creme-brulee"


def test_slugify_without_alphanumerics_is_empty():
    assert slugify("!!!") == ""
