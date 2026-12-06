import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("A", 10)
    led.receive("B", 5)
    return led


@pytest.mark.parametrize("qty", [0, -1, 1.5, "3", None, True])
def test_receive_rejects_non_positive_int_quantity(qty):
    with pytest.raises(ValueError):
        Ledger().receive("A", qty)


def test_receive_accumulates_per_sku(ledger):
    ledger.receive("A", 3)
    assert ledger.on_hand("A") == 13


def test_unknown_sku_has_zero_stock():
    led = Ledger()
    assert led.on_hand("X") == 0
    assert led.available("X") == 0


def test_reserve_reduces_available_but_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 4})
    assert ledger.available("A") == 6
    assert ledger.on_hand("A") == 10


def test_reserve_across_orders_cannot_exceed_availability(ledger):
    ledger.reserve("o1", {"A": 8})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"A": 3})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 3, 2)


def test_reserve_can_take_exactly_all_available(ledger):
    ledger.reserve("o1", {"A": 10})
    assert ledger.available("A") == 0


def test_reserve_is_all_or_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"A": 2, "B": 99})
    assert ledger.available("A") == 10
    # the failed order id is not left behind as an open reservation
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_reserve_reports_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"B": 99, "A": 99})
    assert exc.value.sku == "A"


def test_reserve_rejects_duplicate_order_id(ledger):
    ledger.reserve("o1", {"A": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 1})
    assert ledger.available("A") == 9


def test_reserve_rejects_empty_order(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reserve_rejects_invalid_quantity(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 0})


def test_reserve_unknown_sku_is_insufficient(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"Z": 1})


def test_reserve_copies_lines(ledger):
    lines = {"A": 4}
    ledger.reserve("o1", lines)
    lines["A"] = 1
    ledger.commit("o1")
    assert ledger.on_hand("A") == 6


def test_release_frees_units(ledger):
    ledger.reserve("o1", {"A": 4})
    ledger.release("o1")
    assert ledger.available("A") == 10
    assert ledger.on_hand("A") == 10


def test_commit_removes_units_from_stock(ledger):
    ledger.reserve("o1", {"A": 4, "B": 1})
    ledger.commit("o1")
    assert (ledger.on_hand("A"), ledger.available("A")) == (6, 6)
    assert (ledger.on_hand("B"), ledger.available("B")) == (4, 4)


def test_commit_returns_total_units_shipped(ledger):
    ledger.reserve("o1", {"A": 4, "B": 1})
    assert ledger.commit("o1") == 5


@pytest.mark.parametrize("op", ["release", "commit"])
def test_closing_unknown_order_raises(ledger, op):
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("nope")


@pytest.mark.parametrize("op", ["release", "commit"])
def test_order_cannot_be_closed_twice(ledger, op):
    ledger.reserve("o1", {"A": 1})
    getattr(ledger, op)("o1")
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("o1")


def test_low_stock_default_lists_skus_with_nothing_available(ledger):
    ledger.reserve("o1", {"B": 5})
    assert ledger.low_stock() == ["B"]


def test_low_stock_threshold_is_inclusive_and_sorted(ledger):
    ledger.reserve("o1", {"A": 5})
    assert ledger.low_stock(5) == ["A", "B"]
    assert ledger.low_stock(4) == []


def test_low_stock_includes_sku_emptied_by_commit(ledger):
    ledger.reserve("o1", {"B": 5})
    ledger.commit("o1")
    assert ledger.low_stock() == ["B"]
