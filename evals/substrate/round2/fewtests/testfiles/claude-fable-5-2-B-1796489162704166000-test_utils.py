from utils import slugify


def test_slugify_lowercases_and_hyphenates():
    assert slugify("Hello World") == "hello-world"


def test_slugify_collapses_and_trims_separators():
    assert slugify("  Hello,   World! -- again ") == "hello-world-again"


def test_slugify_folds_accents_to_ascii():
    assert slugify("Café Crème") == "cafe-creme"


def test_slugify_without_alphanumerics_is_empty():
    assert slugify("!!!") == ""
