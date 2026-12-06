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


def test_reservations_from_different_orders_stack(ledger):
    ledger.reserve("o1", {"A": 4})
    ledger.reserve("o2", {"A": 6})
    assert ledger.available("A") == 0


def test_reserve_beyond_available_raises_with_details(ledger):
    ledger.reserve("o1", {"A": 4})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"A": 7})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 7, 6)


def test_reserve_is_all_or_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"A": 1, "B": 99})
    assert ledger.available("A") == 10
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_reserve_reports_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"B": 99, "A": 99})
    assert exc.value.sku == "A"


def test_reserve_unreceived_sku_is_insufficient(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"X": 1})


def test_reserve_duplicate_order_id_rejected_and_keeps_original(ledger):
    ledger.reserve("o1", {"A": 4})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 1})
    assert ledger.available("A") == 6


def test_reserve_empty_order_rejected(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


@pytest.mark.parametrize("qty", [0, -2, True])
def test_reserve_rejects_invalid_line_quantity(ledger, qty):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": qty})


def test_reserve_does_not_alias_callers_dict(ledger):
    lines = {"A": 4}
    ledger.reserve("o1", lines)
    lines["A"] = 1
    assert ledger.commit("o1") == 4


def test_release_frees_units(ledger):
    ledger.reserve("o1", {"A": 4})
    ledger.release("o1")
    assert ledger.available("A") == 10
    assert ledger.on_hand("A") == 10


def test_release_allows_order_id_reuse(ledger):
    ledger.reserve("o1", {"A": 4})
    ledger.release("o1")
    ledger.reserve("o1", {"A": 2})
    assert ledger.available("A") == 8


def test_commit_removes_units_from_stock_and_returns_total(ledger):
    ledger.reserve("o1", {"A": 4, "B": 2})
    assert ledger.commit("o1") == 6
    assert ledger.on_hand("A") == 6
    assert ledger.on_hand("B") == 3
    assert ledger.available("A") == 6


@pytest.mark.parametrize("action", ["release", "commit"])
def test_closing_an_order_twice_raises_unknown_order(ledger, action):
    ledger.reserve("o1", {"A": 1})
    getattr(ledger, action)("o1")
    with pytest.raises(UnknownOrder):
        getattr(ledger, action)("o1")


@pytest.mark.parametrize("action", ["release", "commit"])
def test_closing_never_reserved_order_raises_unknown_order(ledger, action):
    with pytest.raises(UnknownOrder):
        getattr(ledger, action)("nope")


def test_low_stock_default_lists_only_fully_reserved_or_empty_skus(ledger):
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
