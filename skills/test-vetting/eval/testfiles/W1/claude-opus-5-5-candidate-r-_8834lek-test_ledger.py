import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


def stocked(**skus):
    ledger = Ledger()
    for sku, qty in skus.items():
        ledger.receive(sku, qty)
    return ledger


@pytest.mark.parametrize(
    "qty",
    [0, -1, 1.0, pytest.param(True, id="bool-is-not-a-quantity"), "1"],
)
def test_receive_rejects_non_positive_int(qty):
    ledger = stocked(a=5)
    with pytest.raises(ValueError):
        ledger.receive("a", qty)
    assert ledger.on_hand("a") == 5


def test_receive_accumulates():
    ledger = stocked(a=2)
    ledger.receive("a", 3)
    assert ledger.on_hand("a") == 5


def test_reserve_reduces_available_but_not_on_hand():
    ledger = stocked(a=5)
    ledger.reserve("o1", {"a": 2})
    assert (ledger.available("a"), ledger.on_hand("a")) == (3, 5)


@pytest.mark.parametrize("qty, ok", [(4, True), (5, True), (6, False)])
def test_reserve_up_to_available(qty, ok):
    ledger = stocked(a=5)
    if ok:
        ledger.reserve("o1", {"a": qty})
        assert ledger.available("a") == 5 - qty
    else:
        with pytest.raises(InsufficientStock):
            ledger.reserve("o1", {"a": qty})


def test_reserve_counts_other_orders_holds():
    ledger = stocked(a=5)
    ledger.reserve("o1", {"a": 3})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"a": 3})
    assert exc.value.available == 2


def test_reserve_is_all_or_nothing():
    ledger = stocked(a=5, b=1)
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"a": 2, "b": 2})
    assert (ledger.available("a"), ledger.available("b")) == (5, 1)


def test_reserve_reports_first_short_sku_in_sorted_order():
    ledger = stocked(a=1, b=1, c=1)
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"c": 2, "a": 1, "b": 3})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("b", 3, 1)


def test_reserve_unknown_sku_is_short():
    ledger = Ledger()
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"x": 1})
    assert exc.value.available == 0


def test_reserve_rejects_duplicate_order_and_keeps_first_hold():
    ledger = stocked(a=5)
    ledger.reserve("o1", {"a": 2})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"a": 1})
    assert ledger.available("a") == 3


def test_reserve_rejects_empty_order():
    with pytest.raises(ValueError):
        stocked(a=5).reserve("o1", {})


def test_reserve_rejects_bad_line_qty_and_reserves_nothing():
    ledger = stocked(a=5, b=5)
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"a": 1, "b": 0})
    assert ledger.available("a") == 5


def test_reserve_is_unaffected_by_later_changes_to_lines():
    ledger = stocked(a=5)
    lines = {"a": 2}
    ledger.reserve("o1", lines)
    lines["a"] = 4
    assert ledger.commit("o1") == 2


def test_release_frees_units():
    ledger = stocked(a=5)
    ledger.reserve("o1", {"a": 5})
    ledger.release("o1")
    assert (ledger.available("a"), ledger.on_hand("a")) == (5, 5)


def test_commit_removes_units_from_stock_and_returns_total():
    ledger = stocked(a=5, b=5)
    ledger.reserve("o1", {"a": 2, "b": 3})
    assert ledger.commit("o1") == 5
    assert (ledger.on_hand("a"), ledger.on_hand("b")) == (3, 2)
    assert (ledger.available("a"), ledger.available("b")) == (3, 2)


@pytest.mark.parametrize("finish", ["release", "commit"])
def test_order_cannot_be_finished_twice(finish):
    ledger = stocked(a=5)
    ledger.reserve("o1", {"a": 2})
    getattr(ledger, finish)("o1")
    with pytest.raises(UnknownOrder):
        getattr(ledger, finish)("o1")
    assert ledger.on_hand("a") == (3 if finish == "commit" else 5)


@pytest.mark.parametrize("finish", ["release", "commit"])
def test_unknown_order_raises(finish):
    with pytest.raises(UnknownOrder):
        getattr(stocked(a=5), finish)("nope")


def test_low_stock_default_lists_skus_with_nothing_available():
    ledger = stocked(a=2, b=2, c=3)
    ledger.reserve("o1", {"a": 2, "b": 1})
    assert ledger.low_stock() == ["a"]


@pytest.mark.parametrize("threshold, expected", [(2, []), (3, ["b"]), (4, ["a", "b"])])
def test_low_stock_threshold_is_inclusive(threshold, expected):
    ledger = stocked(a=4, b=3)
    assert ledger.low_stock(threshold) == expected
