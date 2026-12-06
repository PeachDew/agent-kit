import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("A", 5)
    led.receive("B", 3)
    return led


def test_receive_accumulates_on_hand():
    led = Ledger()
    led.receive("A", 2)
    led.receive("A", 3)
    assert led.on_hand("A") == 5


@pytest.mark.parametrize(
    "qty",
    [0, -1, 1.0, pytest.param(True, id="bool")],
)
def test_receive_rejects_non_positive_int(qty):
    with pytest.raises(ValueError):
        Ledger().receive("A", qty)


def test_reserve_reduces_available_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 2})
    assert (ledger.available("A"), ledger.on_hand("A")) == (3, 5)


def test_reserve_allows_exactly_available(ledger):
    ledger.reserve("o1", {"A": 5})
    assert ledger.available("A") == 0


def test_reserve_one_over_available_raises(ledger):
    ledger.reserve("o1", {"A": 2})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"A": 4})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 4, 3)


def test_reserve_unknown_sku_is_insufficient(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"Z": 1})


def test_reserve_short_line_reserves_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"A": 1, "B": 4})
    assert ledger.available("A") == 5


def test_reserve_reports_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"B": 4, "A": 6})
    assert exc.value.sku == "A"


@pytest.mark.parametrize(
    "lines",
    [{}, {"A": 0}, {"A": -1}],
    ids=["empty", "zero", "negative"],
)
def test_reserve_rejects_invalid_lines(ledger, lines):
    with pytest.raises(ValueError):
        ledger.reserve("o1", lines)


def test_reserve_rejects_duplicate_order_id(ledger):
    ledger.reserve("o1", {"A": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"B": 1})


def test_reserve_is_unaffected_by_later_changes_to_lines(ledger):
    lines = {"A": 2}
    ledger.reserve("o1", lines)
    lines["A"] = 5
    assert ledger.available("A") == 3


def test_release_frees_reserved_units(ledger):
    ledger.reserve("o1", {"A": 2})
    ledger.release("o1")
    assert ledger.available("A") == 5


def test_commit_removes_units_from_stock(ledger):
    ledger.reserve("o1", {"A": 2, "B": 1})
    ledger.commit("o1")
    assert (ledger.on_hand("A"), ledger.available("A"), ledger.on_hand("B")) == (3, 3, 2)


def test_commit_returns_total_units_shipped(ledger):
    ledger.reserve("o1", {"A": 2, "B": 1})
    assert ledger.commit("o1") == 3


@pytest.mark.parametrize("op", ["release", "commit"])
def test_unknown_order_raises(ledger, op):
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("nope")


@pytest.mark.parametrize("op", ["release", "commit"])
def test_order_cannot_be_closed_twice(ledger, op):
    ledger.reserve("o1", {"A": 1})
    ledger.commit("o1")
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("o1")


def test_low_stock_default_lists_only_fully_reserved(ledger):
    ledger.reserve("o1", {"A": 5, "B": 2})  # A: 0 available, B: 1
    assert ledger.low_stock() == ["A"]


@pytest.mark.parametrize(
    "threshold, expected",
    [(1, []), (2, ["B"]), (3, ["B"]), (4, ["A", "B"])],
)
def test_low_stock_threshold_is_inclusive_and_sorted(ledger, threshold, expected):
    ledger.reserve("o1", {"A": 1, "B": 1})  # A: 4 available, B: 2
    assert ledger.low_stock(threshold) == expected
