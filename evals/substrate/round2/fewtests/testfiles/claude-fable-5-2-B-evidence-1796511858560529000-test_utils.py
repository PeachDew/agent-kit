from utils import slugify


def test_slugify_collapses_punctuation_and_spaces_into_single_hyphens():
    assert slugify("  Hello,   World! -- 2nd Edition ") == "hello-world-2nd-edition"


def test_slugify_strips_accents_instead_of_dropping_letters():
    assert slugify("Café Déjà Vu") == "cafe-deja-vu"


def test_slugify_returns_empty_string_when_nothing_is_sluggable():
    assert slugify("!!!") == ""
