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


def test_reserve_reduces_available_but_not_on_hand(ledger):
    ledger.reserve("o1", {"apple": 4})
    assert (ledger.available("apple"), ledger.on_hand("apple")) == (6, 10)


def test_reserve_allows_exactly_the_available_quantity(ledger):
    ledger.reserve("o1", {"pear": 5})
    assert ledger.available("pear") == 0


def test_reserve_counts_other_orders_holds(ledger):
    ledger.reserve("o1", {"pear": 3})
    with pytest.raises(InsufficientStock):
        ledger.reserve("o2", {"pear": 3})


def test_reserve_unreceived_sku_is_short():
    with pytest.raises(InsufficientStock):
        Ledger().reserve("o1", {"plum": 1})


def test_reserve_with_one_short_line_reserves_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"apple": 2, "pear": 6})
    assert ledger.available("apple") == 10


def test_insufficient_stock_names_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"pear": 6, "apple": 11})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == (
        "apple",
        11,
        10,
    )


def test_reserve_rejects_duplicate_order_id(ledger):
    ledger.reserve("o1", {"apple": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"pear": 1})


def test_reserve_rejects_empty_order(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reserve_rejects_invalid_line_quantity(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"apple": 0})


def test_reserve_copies_lines_so_caller_mutation_has_no_effect(ledger):
    lines = {"apple": 4}
    ledger.reserve("o1", lines)
    lines["apple"] = 9
    assert ledger.available("apple") == 6


def test_release_makes_units_available_again(ledger):
    ledger.reserve("o1", {"apple": 4})
    ledger.release("o1")
    assert (ledger.available("apple"), ledger.on_hand("apple")) == (10, 10)


def test_commit_removes_units_from_stock(ledger):
    ledger.reserve("o1", {"apple": 4, "pear": 2})
    ledger.commit("o1")
    assert (ledger.on_hand("apple"), ledger.on_hand("pear")) == (6, 3)


def test_commit_returns_total_units_shipped(ledger):
    ledger.reserve("o1", {"apple": 4, "pear": 2})
    assert ledger.commit("o1") == 6


def test_commit_leaves_other_holds_in_place(ledger):
    ledger.reserve("o1", {"apple": 4})
    ledger.reserve("o2", {"apple": 3})
    ledger.commit("o1")
    assert ledger.available("apple") == 3


@pytest.mark.parametrize("action", ["release", "commit"])
def test_unknown_order_raises(ledger, action):
    with pytest.raises(UnknownOrder):
        getattr(ledger, action)("nope")


@pytest.mark.parametrize("first", ["release", "commit"])
def test_order_cannot_be_closed_twice(ledger, first):
    ledger.reserve("o1", {"apple": 1})
    getattr(ledger, first)("o1")
    with pytest.raises(UnknownOrder):
        ledger.commit("o1")


def test_closed_order_id_can_be_reused(ledger):
    ledger.reserve("o1", {"apple": 1})
    ledger.release("o1")
    ledger.reserve("o1", {"apple": 2})
    assert ledger.available("apple") == 8


def test_low_stock_default_lists_skus_with_nothing_available(ledger):
    ledger.reserve("o1", {"pear": 5})
    assert ledger.low_stock() == ["pear"]


def test_low_stock_threshold_is_inclusive_and_sorted():
    led = Ledger()
    for sku, qty in [("c", 3), ("a", 2), ("b", 4)]:
        led.receive(sku, qty)
    assert led.low_stock(threshold=3) == ["a", "c"]


def test_low_stock_includes_sku_fully_shipped(ledger):
    ledger.reserve("o1", {"pear": 5})
    ledger.commit("o1")
    assert ledger.low_stock() == ["pear"]
