from utils import slugify


def test_slugify_collapses_punctuation_and_spaces():
    assert slugify("  Hello, World!  ") == "hello-world"


def test_slugify_strips_accents():
    assert slugify("Café Crème") == "cafe-creme"


def test_slugify_without_alphanumerics_is_empty():
    assert slugify("!!!") == ""
