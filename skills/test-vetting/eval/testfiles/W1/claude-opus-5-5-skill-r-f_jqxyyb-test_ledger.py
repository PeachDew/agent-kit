import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("apple", 10)
    led.receive("pear", 5)
    return led


def test_receive_accumulates_on_hand():
    led = Ledger()
    led.receive("apple", 3)
    led.receive("apple", 4)
    assert led.on_hand("apple") == 7


@pytest.mark.parametrize(
    "qty",
    [0, -1, 1.5, "3", None, pytest.param(True, id="bool-is-not-a-quantity")],
)
def test_receive_rejects_non_positive_int_quantity(qty):
    led = Ledger()
    with pytest.raises(ValueError):
        led.receive("apple", qty)
    assert led.on_hand("apple") == 0


def test_unknown_sku_has_zero_on_hand_and_available():
    led = Ledger()
    assert (led.on_hand("ghost"), led.available("ghost")) == (0, 0)


def test_reserve_reduces_available_but_not_on_hand(ledger):
    ledger.reserve("o1", {"apple": 4})
    assert (ledger.on_hand("apple"), ledger.available("apple")) == (10, 6)


def test_reserve_allows_exactly_all_available(ledger):
    ledger.reserve("o1", {"apple": 10})
    assert ledger.available("apple") == 0


def test_reserve_short_line_reserves_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"apple": 2, "pear": 6})
    assert (ledger.available("apple"), ledger.available("pear")) == (10, 5)


def test_reserve_reports_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"pear": 6, "apple": 11})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == (
        "apple",
        11,
        10,
    )


def test_reserve_counts_other_orders_holds(ledger):
    ledger.reserve("o1", {"pear": 3})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"pear": 3})
    assert exc.value.available == 2


def test_reserve_invalid_quantity_reserves_nothing(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"apple": 2, "pear": 0})
    assert ledger.available("apple") == 10


def test_reserve_rejects_duplicate_order_id(ledger):
    ledger.reserve("o1", {"apple": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"pear": 1})
    assert ledger.available("pear") == 5


def test_reserve_rejects_empty_order(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reserve_is_unaffected_by_later_mutation_of_lines(ledger):
    lines = {"apple": 2}
    ledger.reserve("o1", lines)
    lines["apple"] = 9
    assert ledger.available("apple") == 8


def test_release_makes_units_available_again(ledger):
    ledger.reserve("o1", {"apple": 4})
    ledger.release("o1")
    assert (ledger.on_hand("apple"), ledger.available("apple")) == (10, 10)


def test_release_frees_order_id_for_reuse(ledger):
    ledger.reserve("o1", {"apple": 4})
    ledger.release("o1")
    ledger.reserve("o1", {"apple": 1})
    assert ledger.available("apple") == 9


def test_release_unknown_order_raises(ledger):
    with pytest.raises(UnknownOrder):
        ledger.release("nope")


def test_commit_removes_units_from_stock(ledger):
    ledger.reserve("o1", {"apple": 4, "pear": 1})
    ledger.commit("o1")
    assert (ledger.on_hand("apple"), ledger.on_hand("pear")) == (6, 4)


def test_commit_keeps_available_unchanged(ledger):
    ledger.reserve("o1", {"apple": 4})
    ledger.commit("o1")
    assert ledger.available("apple") == 6


def test_commit_returns_total_units_shipped(ledger):
    ledger.reserve("o1", {"apple": 4, "pear": 1})
    assert ledger.commit("o1") == 5


def test_commit_twice_raises(ledger):
    ledger.reserve("o1", {"apple": 4})
    ledger.commit("o1")
    with pytest.raises(UnknownOrder):
        ledger.commit("o1")


def test_commit_after_release_raises(ledger):
    ledger.reserve("o1", {"apple": 4})
    ledger.release("o1")
    with pytest.raises(UnknownOrder):
        ledger.commit("o1")


def test_low_stock_default_lists_skus_with_nothing_available(ledger):
    ledger.reserve("o1", {"pear": 5})
    assert ledger.low_stock() == ["pear"]


def test_low_stock_includes_skus_at_threshold(ledger):
    ledger.reserve("o1", {"apple": 5})
    assert ledger.low_stock(threshold=5) == ["apple", "pear"]


def test_low_stock_excludes_skus_above_threshold(ledger):
    assert ledger.low_stock(threshold=4) == []


def test_low_stock_includes_fully_shipped_sku(ledger):
    ledger.reserve("o1", {"pear": 5})
    ledger.commit("o1")
    assert ledger.low_stock() == ["pear"]
