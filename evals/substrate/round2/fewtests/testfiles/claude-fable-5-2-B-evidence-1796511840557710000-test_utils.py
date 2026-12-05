from utils import slugify


def test_slugify_collapses_punctuation_and_whitespace():
    assert slugify("  Hello,   World! -- Again ") == "hello-world-again"


def test_slugify_reduces_accented_letters_to_ascii():
    assert slugify("Crème Brûlée") == "creme-brulee"


def test_slugify_without_alphanumerics_is_empty():
    assert slugify("!!!") == ""
