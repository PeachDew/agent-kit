import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("apple", 10)
    led.receive("pear", 5)
    return led


def test_reservation_reduces_available_but_not_on_hand(ledger):
    ledger.reserve("o1", {"apple": 3})
    assert ledger.on_hand("apple") == 10
    assert ledger.available("apple") == 7


def test_holds_from_several_orders_add_up(ledger):
    ledger.reserve("o1", {"apple": 6})
    with pytest.raises(InsufficientStock):
        ledger.reserve("o2", {"apple": 5})
    ledger.reserve("o2", {"apple": 4})
    assert ledger.available("apple") == 0


def test_reserve_is_all_or_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"apple": 2, "pear": 6})
    assert ledger.available("apple") == 10
    assert ledger.available("pear") == 5
    # The failed order id is not left holding anything.
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_insufficient_stock_reports_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"pear": 9, "apple": 11})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("apple", 11, 10)


def test_reserving_unknown_sku_is_short(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"plum": 1})
    assert exc.value.available == 0


def test_invalid_line_quantity_reserves_nothing(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"apple": 2, "pear": 0})
    assert ledger.available("apple") == 10


def test_duplicate_order_id_rejected(ledger):
    ledger.reserve("o1", {"apple": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"pear": 1})
    assert ledger.available("pear") == 5


def test_empty_order_rejected(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


@pytest.mark.parametrize("qty", [0, -1, 1.5, "3", True, None])
def test_receive_rejects_non_positive_int(qty):
    led = Ledger()
    with pytest.raises(ValueError):
        led.receive("apple", qty)
    assert led.on_hand("apple") == 0


def test_release_frees_units_and_closes_order(ledger):
    ledger.reserve("o1", {"apple": 4})
    ledger.release("o1")
    assert ledger.available("apple") == 10
    assert ledger.on_hand("apple") == 10
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_commit_removes_units_from_stock_and_returns_total(ledger):
    ledger.reserve("o1", {"apple": 4, "pear": 2})
    assert ledger.commit("o1") == 6
    assert ledger.on_hand("apple") == 6
    assert ledger.available("apple") == 6
    assert ledger.on_hand("pear") == 3


def test_commit_twice_does_not_ship_twice(ledger):
    ledger.reserve("o1", {"apple": 4})
    ledger.commit("o1")
    with pytest.raises(UnknownOrder):
        ledger.commit("o1")
    assert ledger.on_hand("apple") == 6


def test_order_id_reusable_after_close(ledger):
    ledger.reserve("o1", {"apple": 1})
    ledger.release("o1")
    ledger.reserve("o1", {"apple": 2})
    assert ledger.available("apple") == 8


def test_low_stock_uses_available_and_is_sorted():
    led = Ledger()
    for sku in ("c", "a", "b"):
        led.receive(sku, 5)
    led.reserve("o1", {"c": 5, "a": 5})
    assert led.low_stock() == ["a", "c"]
    assert led.low_stock(threshold=5) == ["a", "b", "c"]
    assert led.low_stock(threshold=-1) == []
