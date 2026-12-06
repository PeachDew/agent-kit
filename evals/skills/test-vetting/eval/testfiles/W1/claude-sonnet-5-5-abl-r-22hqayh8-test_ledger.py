import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("A", 5)
    led.receive("B", 3)
    return led


def test_receive_accumulates(ledger):
    ledger.receive("A", 2)
    assert ledger.on_hand("A") == 7
    assert ledger.on_hand("missing") == 0


@pytest.mark.parametrize("qty", [0, -1, 1.5, "2", True, None])
def test_invalid_quantity_rejected(ledger, qty):
    with pytest.raises(ValueError):
        ledger.receive("A", qty)
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": qty})


def test_reserve_reduces_available_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 2, "B": 1})
    assert ledger.available("A") == 3
    assert ledger.on_hand("A") == 5
    assert ledger.available("B") == 2


def test_reserve_is_all_or_nothing_and_reports_first_short_sku(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"B": 9, "A": 9})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 9, 5)
    assert ledger.available("A") == 5
    assert ledger.available("B") == 3
    ledger.reserve("o1", {"A": 1})  # order id not consumed by the failure


def test_reserve_counts_other_open_holds(ledger):
    ledger.reserve("o1", {"A": 4})
    with pytest.raises(InsufficientStock):
        ledger.reserve("o2", {"A": 2})


def test_reserve_unknown_sku_is_insufficient(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"nope": 1})


def test_reserve_rejects_duplicate_order_and_empty_lines(ledger):
    ledger.reserve("o1", {"A": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"B": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o2", {})


def test_reserve_copies_lines(ledger):
    lines = {"A": 2}
    ledger.reserve("o1", lines)
    lines["A"] = 5
    assert ledger.available("A") == 3


def test_release_frees_units(ledger):
    ledger.reserve("o1", {"A": 5})
    ledger.release("o1")
    assert ledger.available("A") == 5
    assert ledger.on_hand("A") == 5


def test_commit_removes_units_and_returns_total(ledger):
    ledger.reserve("o1", {"A": 2, "B": 3})
    assert ledger.commit("o1") == 5
    assert ledger.on_hand("A") == 3
    assert ledger.available("A") == 3
    assert ledger.on_hand("B") == 0


@pytest.mark.parametrize("op", ["release", "commit"])
def test_closed_or_unknown_order_raises(ledger, op):
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("ghost")
    ledger.reserve("o1", {"A": 1})
    getattr(ledger, op)("o1")
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("o1")


def test_low_stock(ledger):
    assert ledger.low_stock() == []
    ledger.reserve("o1", {"B": 3})
    assert ledger.low_stock() == ["B"]
    assert ledger.low_stock(threshold=2) == ["B"]
    assert ledger.low_stock(threshold=5) == ["A", "B"]


def test_low_stock_includes_fully_shipped_sku(ledger):
    ledger.reserve("o1", {"B": 3})
    ledger.commit("o1")
    assert ledger.low_stock() == ["B"]
