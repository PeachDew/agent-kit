import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("apple", 10)
    led.receive("pear", 5)
    return led


def test_receive_accumulates_across_calls(ledger):
    ledger.receive("apple", 3)
    assert ledger.on_hand("apple") == 13


def test_unknown_sku_has_zero_on_hand_and_available():
    led = Ledger()
    assert (led.on_hand("ghost"), led.available("ghost")) == (0, 0)


@pytest.mark.parametrize(
    "qty",
    [0, -1, 1.5, "3", None, pytest.param(True, id="bool-is-not-a-quantity")],
)
def test_receive_rejects_non_positive_int_quantity(qty):
    with pytest.raises(ValueError):
        Ledger().receive("apple", qty)


def test_reserve_lowers_available_but_not_on_hand(ledger):
    ledger.reserve("o1", {"apple": 4})
    assert (ledger.on_hand("apple"), ledger.available("apple")) == (10, 6)


def test_reserve_can_take_exactly_all_available(ledger):
    ledger.reserve("o1", {"apple": 10})
    assert ledger.available("apple") == 0


def test_reservations_from_different_orders_add_up(ledger):
    ledger.reserve("o1", {"apple": 4})
    ledger.reserve("o2", {"apple": 5})
    assert ledger.available("apple") == 1


def test_reserve_short_line_raises_with_details(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"apple": 11})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("apple", 11, 10)


def test_reserve_short_line_reserves_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"apple": 2, "pear": 6})
    assert (ledger.available("apple"), ledger.available("pear")) == (10, 5)


def test_reserve_reports_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"pear": 6, "apple": 11})
    assert exc.value.sku == "apple"


def test_reserve_counts_other_orders_holds(ledger):
    ledger.reserve("o1", {"apple": 8})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"apple": 3})
    assert exc.value.available == 2


def test_reserve_failed_order_id_can_be_reused(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"apple": 11})
    ledger.reserve("o1", {"apple": 1})
    assert ledger.available("apple") == 9


def test_reserve_rejects_duplicate_order_id(ledger):
    ledger.reserve("o1", {"apple": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"pear": 1})


def test_reserve_rejects_empty_order(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reserve_invalid_quantity_reserves_nothing(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"apple": 2, "pear": 0})
    assert ledger.available("apple") == 10


def test_reserve_is_unaffected_by_later_changes_to_lines(ledger):
    lines = {"apple": 2}
    ledger.reserve("o1", lines)
    lines["apple"] = 9
    assert ledger.available("apple") == 8


def test_release_makes_units_available_again(ledger):
    ledger.reserve("o1", {"apple": 4, "pear": 5})
    ledger.release("o1")
    assert (ledger.available("apple"), ledger.available("pear")) == (10, 5)


def test_commit_removes_units_from_stock(ledger):
    ledger.reserve("o1", {"apple": 4, "pear": 2})
    ledger.commit("o1")
    assert (ledger.on_hand("apple"), ledger.available("apple")) == (6, 6)


def test_commit_returns_total_units_shipped(ledger):
    ledger.reserve("o1", {"apple": 4, "pear": 2})
    assert ledger.commit("o1") == 6


def test_commit_closes_the_order(ledger):
    ledger.reserve("o1", {"apple": 4})
    ledger.commit("o1")
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


@pytest.mark.parametrize("action", ["release", "commit"])
def test_unknown_order_raises(ledger, action):
    with pytest.raises(UnknownOrder):
        getattr(ledger, action)("nope")


def test_low_stock_default_lists_fully_reserved_skus(ledger):
    ledger.reserve("o1", {"pear": 5})
    assert ledger.low_stock() == ["pear"]


def test_low_stock_threshold_is_inclusive_and_sorted(ledger):
    ledger.receive("fig", 7)
    assert ledger.low_stock(threshold=7) == ["fig", "pear"]
