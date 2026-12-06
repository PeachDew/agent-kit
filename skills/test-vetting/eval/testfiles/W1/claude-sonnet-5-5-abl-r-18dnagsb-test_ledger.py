import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    l = Ledger()
    l.receive("A", 10)
    l.receive("B", 5)
    return l


def test_reserve_reduces_available_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 4})
    assert ledger.on_hand("A") == 10
    assert ledger.available("A") == 6


def test_reserve_is_all_or_nothing_and_reports_first_short_sku_sorted(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"B": 99, "A": 99})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 99, 10)
    assert ledger.available("A") == 10
    assert ledger.available("B") == 5
    ledger.reserve("o1", {"A": 1})  # order id not left behind by the failure


def test_reservations_accumulate_against_availability(ledger):
    ledger.reserve("o1", {"A": 6})
    with pytest.raises(InsufficientStock):
        ledger.reserve("o2", {"A": 5})
    ledger.reserve("o2", {"A": 4})
    assert ledger.available("A") == 0


def test_reserve_rejects_duplicate_order_and_empty_lines(ledger):
    ledger.reserve("o1", {"A": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o2", {})


def test_reserve_unknown_sku_is_insufficient(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"Z": 1})


@pytest.mark.parametrize("qty", [0, -1, 1.5, True, "3", None])
def test_invalid_quantities_rejected(ledger, qty):
    with pytest.raises(ValueError):
        ledger.receive("A", qty)
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": qty})


def test_release_frees_units(ledger):
    ledger.reserve("o1", {"A": 4})
    ledger.release("o1")
    assert ledger.available("A") == 10
    assert ledger.on_hand("A") == 10


def test_commit_removes_units_and_returns_total(ledger):
    ledger.reserve("o1", {"A": 4, "B": 2})
    assert ledger.commit("o1") == 6
    assert ledger.on_hand("A") == 6
    assert ledger.on_hand("B") == 3
    assert ledger.available("A") == 6


@pytest.mark.parametrize("op", ["release", "commit"])
def test_closed_or_unknown_order_raises(ledger, op):
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("nope")
    ledger.reserve("o1", {"A": 1})
    getattr(ledger, op)("o1")
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("o1")


def test_order_id_reusable_after_close(ledger):
    ledger.reserve("o1", {"A": 1})
    ledger.release("o1")
    ledger.reserve("o1", {"A": 1})


def test_low_stock_default_and_threshold_sorted(ledger):
    ledger.receive("C", 1)
    ledger.reserve("o1", {"B": 5, "C": 1})
    assert ledger.low_stock() == ["B", "C"]
    assert ledger.low_stock(threshold=10) == ["A", "B", "C"]
    assert ledger.low_stock(threshold=5) == ["B", "C"]
