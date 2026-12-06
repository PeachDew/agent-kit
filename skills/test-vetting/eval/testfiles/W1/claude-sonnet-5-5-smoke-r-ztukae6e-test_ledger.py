import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("a", 10)
    led.receive("b", 5)
    return led


def test_receive_accumulates(ledger):
    ledger.receive("a", 3)
    assert ledger.on_hand("a") == 13


def test_unknown_sku_has_zero_stock():
    assert Ledger().on_hand("zzz") == 0


@pytest.mark.parametrize(
    "qty",
    [0, -1, 1.5, "3", None, True],
    ids=["zero", "negative", "float", "str", "none", "bool"],
)
def test_receive_rejects_invalid_qty(ledger, qty):
    with pytest.raises(ValueError):
        ledger.receive("a", qty)
    assert ledger.on_hand("a") == 10


def test_reserve_reduces_available_but_not_on_hand(ledger):
    ledger.reserve("o1", {"a": 4})
    assert (ledger.on_hand("a"), ledger.available("a")) == (10, 6)


def test_reserve_can_take_exactly_all_available(ledger):
    ledger.reserve("o1", {"a": 10})
    assert ledger.available("a") == 0


def test_reserve_over_available_counts_other_holds(ledger):
    ledger.reserve("o1", {"a": 8})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"a": 3})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("a", 3, 2)


def test_reserve_is_all_or_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"a": 1, "b": 99})
    assert ledger.available("a") == 10
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_reserve_reports_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"b": 99, "a": 99})
    assert exc.value.sku == "a"


def test_reserve_unreceived_sku_is_insufficient(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"nope": 1})
    assert exc.value.available == 0


def test_reserve_duplicate_order_id_rejected(ledger):
    ledger.reserve("o1", {"a": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"a": 1})
    assert ledger.available("a") == 9


def test_reserve_empty_order_rejected(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reserve_rejects_invalid_qty(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"a": 0})


def test_reserve_ignores_later_mutation_of_caller_lines(ledger):
    lines = {"a": 2}
    ledger.reserve("o1", lines)
    lines["a"] = 9
    assert ledger.available("a") == 8


def test_release_frees_units(ledger):
    ledger.reserve("o1", {"a": 4})
    ledger.release("o1")
    assert (ledger.on_hand("a"), ledger.available("a")) == (10, 10)


def test_release_allows_order_id_reuse(ledger):
    ledger.reserve("o1", {"a": 4})
    ledger.release("o1")
    ledger.reserve("o1", {"a": 4})
    assert ledger.available("a") == 6


def test_commit_removes_units_from_stock_and_returns_total(ledger):
    ledger.reserve("o1", {"a": 4, "b": 2})
    shipped = ledger.commit("o1")
    assert shipped == 6
    assert (ledger.on_hand("a"), ledger.available("a")) == (6, 6)
    assert (ledger.on_hand("b"), ledger.available("b")) == (3, 3)


@pytest.mark.parametrize("op", ["release", "commit"])
def test_unknown_order_raises(ledger, op):
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("missing")


@pytest.mark.parametrize("op", ["release", "commit"])
def test_order_cannot_be_closed_twice(ledger, op):
    ledger.reserve("o1", {"a": 1})
    ledger.commit("o1")
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("o1")


def test_low_stock_default_lists_only_sold_out_skus_sorted(ledger):
    ledger.receive("c", 1)
    ledger.reserve("o1", {"b": 5, "c": 1})
    assert ledger.low_stock() == ["b", "c"]


def test_low_stock_threshold_is_inclusive(ledger):
    ledger.reserve("o1", {"b": 3})  # b available = 2
    assert ledger.low_stock(2) == ["b"]
    assert ledger.low_stock(1) == []


def test_low_stock_counts_reservations_not_just_on_hand(ledger):
    ledger.reserve("o1", {"a": 10})
    assert ledger.low_stock() == ["a"]
