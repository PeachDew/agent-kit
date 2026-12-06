import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


def make_ledger(**stock):
    ledger = Ledger()
    for sku, qty in stock.items():
        ledger.receive(sku, qty)
    return ledger


def test_receive_accumulates_per_sku():
    ledger = make_ledger(A=3)
    ledger.receive("A", 4)
    assert ledger.on_hand("A") == 7


@pytest.mark.parametrize(
    "qty",
    [
        0,
        -1,
        1.0,
        pytest.param(True, id="bool-is-not-a-quantity"),
    ],
)
def test_receive_rejects_non_positive_int(qty):
    ledger = make_ledger(A=2)
    with pytest.raises(ValueError):
        ledger.receive("A", qty)
    assert ledger.on_hand("A") == 2


def test_reserve_reduces_available_but_not_on_hand():
    ledger = make_ledger(A=5)
    ledger.reserve("o1", {"A": 2})
    assert (ledger.on_hand("A"), ledger.available("A")) == (5, 3)


def test_reserve_counts_holds_from_all_orders():
    ledger = make_ledger(A=5)
    ledger.reserve("o1", {"A": 2})
    ledger.reserve("o2", {"A": 3})
    assert ledger.available("A") == 0


def test_reserve_exactly_available_succeeds():
    ledger = make_ledger(A=5)
    ledger.reserve("o1", {"A": 5})
    assert ledger.available("A") == 0


def test_reserve_one_over_available_raises_with_details():
    ledger = make_ledger(A=5)
    ledger.reserve("o1", {"A": 2})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"A": 4})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 4, 3)
    assert ledger.available("A") == 3


def test_reserve_unknown_sku_is_short():
    ledger = Ledger()
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"X": 1})
    assert exc.value.available == 0


def test_reserve_is_all_or_nothing():
    ledger = make_ledger(A=5, B=1)
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"A": 2, "B": 2})
    assert ledger.available("A") == 5
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_reserve_reports_first_short_sku_in_sorted_order():
    ledger = make_ledger(A=1, B=1)
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"B": 2, "A": 2})
    assert exc.value.sku == "A"


def test_reserve_invalid_qty_reserves_nothing():
    ledger = make_ledger(A=5, B=5)
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 2, "B": 0})
    assert ledger.available("A") == 5


def test_reserve_rejects_empty_order():
    with pytest.raises(ValueError):
        make_ledger(A=1).reserve("o1", {})


def test_reserve_rejects_duplicate_order_id():
    ledger = make_ledger(A=5)
    ledger.reserve("o1", {"A": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 1})
    assert ledger.available("A") == 4


def test_reserve_copies_lines():
    ledger = make_ledger(A=5)
    lines = {"A": 2}
    ledger.reserve("o1", lines)
    lines["A"] = 5
    assert ledger.available("A") == 3


def test_release_frees_units():
    ledger = make_ledger(A=5)
    ledger.reserve("o1", {"A": 2})
    ledger.release("o1")
    assert (ledger.on_hand("A"), ledger.available("A")) == (5, 5)


def test_commit_removes_units_from_stock_and_returns_total():
    ledger = make_ledger(A=5, B=4)
    ledger.reserve("o1", {"A": 2, "B": 3})
    assert ledger.commit("o1") == 5
    assert (ledger.on_hand("A"), ledger.available("A")) == (3, 3)
    assert (ledger.on_hand("B"), ledger.available("B")) == (1, 1)


@pytest.mark.parametrize("op", ["release", "commit"])
def test_unknown_order_raises(op):
    ledger = make_ledger(A=5)
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("nope")
    assert ledger.on_hand("A") == 5


@pytest.mark.parametrize("op", ["release", "commit"])
def test_order_cannot_be_closed_twice(op):
    ledger = make_ledger(A=5)
    ledger.reserve("o1", {"A": 2})
    ledger.commit("o1")
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("o1")
    assert ledger.on_hand("A") == 3


@pytest.mark.parametrize(
    "threshold, expected",
    [
        (1, ["A"]),
        (2, ["A", "B"]),
        (3, ["A", "B", "C"]),
    ],
)
def test_low_stock_includes_skus_at_or_below_threshold_sorted(threshold, expected):
    ledger = make_ledger(C=3, B=2, A=1)
    assert ledger.low_stock(threshold) == expected


def test_low_stock_default_lists_only_fully_reserved():
    ledger = make_ledger(A=2, B=2)
    ledger.reserve("o1", {"A": 2, "B": 1})
    assert ledger.low_stock() == ["A"]
