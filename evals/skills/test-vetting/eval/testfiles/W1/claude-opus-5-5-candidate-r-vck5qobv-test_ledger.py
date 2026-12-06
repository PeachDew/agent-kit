import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("A", 5)
    led.receive("B", 3)
    return led


@pytest.mark.parametrize(
    "qty",
    [0, -1, 1.0, pytest.param(True, id="bool-is-not-a-quantity"), "2"],
)
def test_receive_rejects_non_positive_int_quantity(qty):
    led = Ledger()
    with pytest.raises(ValueError):
        led.receive("A", qty)
    assert led.on_hand("A") == 0


def test_receive_accumulates_per_sku(ledger):
    ledger.receive("A", 2)
    assert ledger.on_hand("A") == 7


def test_available_subtracts_holds_from_every_order(ledger):
    ledger.reserve("o1", {"A": 2})
    ledger.reserve("o2", {"A": 1, "B": 1})
    assert (ledger.available("A"), ledger.on_hand("A")) == (2, 5)


def test_reserve_accepts_exactly_the_available_quantity(ledger):
    ledger.reserve("o1", {"A": 5})
    assert ledger.available("A") == 0


def test_reserve_one_over_available_raises_with_details(ledger):
    ledger.reserve("o1", {"A": 2})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"A": 4})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 4, 3)


def test_reserve_unknown_sku_is_insufficient(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"Z": 1})
    assert exc.value.available == 0


def test_reserve_short_line_reserves_nothing(ledger):
    # "A" is fine and checked first; "B" is short.
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"B": 4, "A": 1})
    assert ledger.available("A") == 5


def test_reserve_reports_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"B": 9, "A": 9})
    assert exc.value.sku == "A"


def test_reserve_invalid_quantity_reserves_nothing(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 1, "B": 0})
    assert ledger.available("A") == 5


def test_reserve_rejects_duplicate_order_id(ledger):
    ledger.reserve("o1", {"A": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 1})
    assert ledger.available("A") == 4


def test_reserve_rejects_empty_order(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reserve_is_unaffected_by_later_changes_to_lines(ledger):
    lines = {"A": 2}
    ledger.reserve("o1", lines)
    lines["A"] = 5
    assert ledger.commit("o1") == 2


def test_release_frees_reserved_units(ledger):
    ledger.reserve("o1", {"A": 2})
    ledger.release("o1")
    assert (ledger.available("A"), ledger.on_hand("A")) == (5, 5)


def test_commit_removes_units_from_stock_and_returns_total(ledger):
    ledger.reserve("o1", {"A": 2, "B": 3})
    shipped = ledger.commit("o1")
    assert shipped == 5
    assert (ledger.on_hand("A"), ledger.on_hand("B")) == (3, 0)
    assert (ledger.available("A"), ledger.available("B")) == (3, 0)


@pytest.mark.parametrize("op", ["release", "commit"])
def test_closing_an_order_without_reservation_raises(ledger, op):
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("nope")


@pytest.mark.parametrize("first", ["release", "commit"])
@pytest.mark.parametrize("second", ["release", "commit"])
def test_order_cannot_be_closed_twice(ledger, first, second):
    ledger.reserve("o1", {"A": 2})
    getattr(ledger, first)("o1")
    with pytest.raises(UnknownOrder):
        getattr(ledger, second)("o1")
    assert ledger.on_hand("A") == (3 if first == "commit" else 5)


def test_low_stock_default_lists_skus_with_nothing_available(ledger):
    ledger.receive("C", 1)
    ledger.reserve("o1", {"B": 3})  # fully reserved, still on hand
    assert ledger.low_stock() == ["B"]


@pytest.mark.parametrize(
    "threshold, expected",
    [(2, []), (3, ["B"]), (5, ["A", "B"])],
)
def test_low_stock_threshold_is_inclusive_and_sorted(ledger, threshold, expected):
    assert ledger.low_stock(threshold) == expected
