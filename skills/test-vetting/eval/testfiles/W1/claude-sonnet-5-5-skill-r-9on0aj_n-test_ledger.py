import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    l = Ledger()
    l.receive("A", 10)
    l.receive("B", 5)
    return l


def test_receive_accumulates(ledger):
    ledger.receive("A", 3)
    assert ledger.on_hand("A") == 13


def test_unknown_sku_has_zero_stock(ledger):
    assert ledger.on_hand("Z") == 0
    assert ledger.available("Z") == 0


@pytest.mark.parametrize(
    "qty",
    [0, -1, 1.5, "3", None, True],
    ids=["zero", "negative", "float", "str", "none", "bool"],
)
def test_receive_rejects_invalid_qty(ledger, qty):
    with pytest.raises(ValueError):
        ledger.receive("A", qty)
    assert ledger.on_hand("A") == 10


def test_reserve_reduces_available_but_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 4})
    assert (ledger.on_hand("A"), ledger.available("A")) == (10, 6)


def test_reserve_across_orders_counts_all_holds(ledger):
    ledger.reserve("o1", {"A": 4})
    ledger.reserve("o2", {"A": 6})
    assert ledger.available("A") == 0


def test_reserve_exact_available_succeeds(ledger):
    ledger.reserve("o1", {"B": 5})
    assert ledger.available("B") == 0


def test_reserve_short_raises_with_details(ledger):
    ledger.reserve("o1", {"A": 8})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"A": 3})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 3, 2)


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


def test_reserve_sku_never_received_is_insufficient(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"Z": 1})
    assert exc.value.available == 0


def test_reserve_duplicate_order_id_rejected_and_keeps_original(ledger):
    ledger.reserve("o1", {"A": 2})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 1})
    assert ledger.available("A") == 8


def test_reserve_empty_order_rejected(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reserve_invalid_qty_rejected_and_reserves_nothing(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 1, "B": 0})
    assert ledger.available("A") == 10


def test_reserve_copies_lines(ledger):
    lines = {"A": 4}
    ledger.reserve("o1", lines)
    lines["A"] = 100
    assert ledger.commit("o1") == 4


def test_release_frees_units(ledger):
    ledger.reserve("o1", {"A": 4})
    ledger.release("o1")
    assert (ledger.on_hand("A"), ledger.available("A")) == (10, 10)


def test_commit_removes_units_from_stock_and_returns_total_shipped(ledger):
    ledger.reserve("o1", {"A": 4, "B": 2})
    shipped = ledger.commit("o1")
    assert shipped == 6
    assert (ledger.on_hand("A"), ledger.on_hand("B")) == (6, 3)
    assert (ledger.available("A"), ledger.available("B")) == (6, 3)


@pytest.mark.parametrize("action", ["release", "commit"])
def test_closed_or_unknown_order_raises(ledger, action):
    with pytest.raises(UnknownOrder):
        getattr(ledger, action)("nope")


@pytest.mark.parametrize("first", ["release", "commit"])
def test_order_cannot_be_closed_twice(ledger, first):
    ledger.reserve("o1", {"A": 4})
    getattr(ledger, first)("o1")
    with pytest.raises(UnknownOrder):
        ledger.commit("o1")


def test_order_id_reusable_after_close(ledger):
    ledger.reserve("o1", {"A": 1})
    ledger.release("o1")
    ledger.reserve("o1", {"A": 1})
    assert ledger.available("A") == 9


def test_low_stock_default_lists_sold_out_skus_sorted(ledger):
    ledger.receive("C", 1)
    ledger.reserve("o1", {"C": 1, "B": 5})
    assert ledger.low_stock() == ["B", "C"]


def test_low_stock_threshold_is_inclusive(ledger):
    ledger.reserve("o1", {"B": 3})  # B available = 2
    assert ledger.low_stock(2) == ["B"]
    assert ledger.low_stock(1) == []


def test_low_stock_uses_available_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 10})
    assert ledger.on_hand("A") == 10
    assert ledger.low_stock() == ["A"]
