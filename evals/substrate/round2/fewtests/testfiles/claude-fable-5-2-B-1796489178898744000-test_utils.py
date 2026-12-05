from utils import slugify


def test_slugify_collapses_punctuation_and_spaces():
    assert slugify("  Hello,   World! -- 2nd Edition ") == "hello-world-2nd-edition"


def test_slugify_reduces_accents_to_ascii():
    assert slugify("Crème Brûlée") == "creme-brulee"


def test_slugify_without_alphanumerics_is_empty():
    assert slugify("!!!") == ""
