from utils import slugify


def test_slugify_collapses_separators_and_trims():
    assert slugify("  Hello,   World! -- Again ") == "hello-world-again"


def test_slugify_folds_accents_to_ascii():
    assert slugify("Crème Brûlée") == "creme-brulee"


def test_slugify_without_alphanumerics_is_empty():
    assert slugify("!!!") == ""
