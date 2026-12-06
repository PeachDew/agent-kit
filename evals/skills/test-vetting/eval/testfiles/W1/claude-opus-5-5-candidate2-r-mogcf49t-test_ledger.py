import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    lg = Ledger()
    lg.receive("A", 5)
    lg.receive("B", 3)
    return lg


def test_receive_accumulates_stock(ledger):
    ledger.receive("A", 2)
    assert ledger.on_hand("A") == 7


@pytest.mark.parametrize(
    "qty",
    [
        0,
        -1,
        pytest.param(True, id="bool"),
        pytest.param(1.0, id="float"),
        pytest.param("1", id="str"),
    ],
)
def test_receive_rejects_non_positive_int(qty):
    with pytest.raises(ValueError):
        Ledger().receive("A", qty)


def test_reserve_reduces_available_but_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 2})
    assert (ledger.available("A"), ledger.on_hand("A")) == (3, 5)


def test_reservations_from_several_orders_add_up(ledger):
    ledger.reserve("o1", {"A": 2})
    ledger.reserve("o2", {"A": 3})
    assert ledger.available("A") == 0


def test_reserve_exactly_available_succeeds(ledger):
    ledger.reserve("o1", {"A": 5})
    assert ledger.available("A") == 0


def test_reserve_one_over_available_raises_with_details(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"A": 6})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 6, 5)


def test_reserve_short_line_reserves_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"A": 1, "B": 4})
    assert ledger.available("A") == 5


def test_reserve_reports_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"B": 4, "A": 6})
    assert exc.value.sku == "A"


def test_reserve_unreceived_sku_raises(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"Z": 1})


def test_reserve_rejects_invalid_line_quantity(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 0})


def test_reserve_rejects_duplicate_order_id(ledger):
    ledger.reserve("o1", {"A": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"B": 1})


def test_reserve_rejects_empty_order(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reserve_is_unaffected_by_later_changes_to_lines(ledger):
    lines = {"A": 2}
    ledger.reserve("o1", lines)
    lines["A"] = 5
    assert ledger.available("A") == 3


def test_release_frees_reserved_units(ledger):
    ledger.reserve("o1", {"A": 2})
    ledger.release("o1")
    assert (ledger.available("A"), ledger.on_hand("A")) == (5, 5)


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


@pytest.mark.parametrize("first", ["release", "commit"])
def test_order_cannot_be_closed_twice(ledger, first):
    ledger.reserve("o1", {"A": 1})
    getattr(ledger, first)("o1")
    with pytest.raises(UnknownOrder):
        ledger.commit("o1")


@pytest.mark.parametrize(
    "threshold, expected",
    [(1, ["C"]), (2, ["B", "C"]), (3, ["A", "B", "C"])],
)
def test_low_stock_includes_skus_at_or_below_threshold(threshold, expected):
    lg = Ledger()
    lg.receive("A", 3)
    lg.receive("B", 2)
    lg.receive("C", 1)
    assert lg.low_stock(threshold) == expected


def test_low_stock_default_lists_only_fully_reserved_skus(ledger):
    ledger.reserve("o1", {"A": 5, "B": 2})
    assert ledger.low_stock() == ["A"]
