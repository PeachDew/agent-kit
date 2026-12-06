import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("A", 10)
    led.receive("B", 5)
    return led


def test_reserve_reduces_available_but_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 3})
    assert ledger.available("A") == 7
    assert ledger.on_hand("A") == 10


def test_short_line_reserves_nothing_and_reports_first_short_sku_sorted(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"C": 1, "B": 6, "A": 2})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("B", 6, 5)
    assert ledger.available("A") == 10
    # The failed order id was not recorded, so it can be retried.
    ledger.reserve("o1", {"A": 2})


def test_release_frees_units_and_closes_order(ledger):
    ledger.reserve("o1", {"A": 4})
    ledger.release("o1")
    assert ledger.available("A") == 10
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_commit_removes_units_from_stock_and_closes_order(ledger):
    ledger.reserve("o1", {"A": 3, "B": 2})
    assert ledger.commit("o1") == 5
    assert ledger.on_hand("A") == 7
    assert ledger.available("A") == 7
    assert ledger.on_hand("B") == 3
    with pytest.raises(UnknownOrder):
        ledger.commit("o1")


def test_reservation_is_isolated_from_caller_mutating_lines(ledger):
    lines = {"A": 3}
    ledger.reserve("o1", lines)
    lines["A"] = 9
    assert ledger.commit("o1") == 3


def test_duplicate_order_id_and_empty_order_rejected(ledger):
    ledger.reserve("o1", {"A": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"B": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o2", {})


@pytest.mark.parametrize("qty", [0, -1, 1.0, True, "1"])
def test_invalid_quantities_rejected(ledger, qty):
    with pytest.raises(ValueError):
        ledger.receive("A", qty)
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": qty})


def test_low_stock_counts_reserved_units(ledger):
    ledger.reserve("o1", {"B": 5})
    assert ledger.low_stock() == ["B"]
    assert ledger.low_stock(threshold=10) == ["A", "B"]
