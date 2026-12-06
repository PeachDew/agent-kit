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


@pytest.mark.parametrize("qty", [0, -1, 1.5, "2", True])
def test_receive_rejects_non_positive_or_non_int(qty):
    with pytest.raises(ValueError):
        Ledger().receive("A", qty)


def test_reservation_reduces_available_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 2})
    assert (ledger.on_hand("A"), ledger.available("A")) == (5, 3)


def test_reserve_exact_available_succeeds(ledger):
    ledger.reserve("o1", {"A": 5})
    assert ledger.available("A") == 0


def test_reserve_one_over_available_raises_with_details(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"A": 6})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 6, 5)


def test_reserve_counts_other_orders_holds(ledger):
    ledger.reserve("o1", {"A": 4})
    with pytest.raises(InsufficientStock):
        ledger.reserve("o2", {"A": 2})


def test_reserve_is_all_or_nothing_and_reports_first_short_sku_sorted(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"B": 99, "A": 1, "C": 1})
    assert exc.value.sku == "B"
    assert ledger.available("A") == 5
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_reserve_unreceived_sku_is_short(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"Z": 1})
    assert exc.value.available == 0


def test_reserve_duplicate_order_id_rejected(ledger):
    ledger.reserve("o1", {"A": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 1})
    assert ledger.available("A") == 4


def test_reserve_empty_lines_rejected(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reserve_rejects_invalid_line_quantity(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 0})


def test_reserve_ignores_later_mutation_of_callers_dict(ledger):
    lines = {"A": 2}
    ledger.reserve("o1", lines)
    lines["A"] = 5
    assert ledger.available("A") == 3


def test_release_frees_units_and_allows_reuse_of_order_id(ledger):
    ledger.reserve("o1", {"A": 5})
    ledger.release("o1")
    assert ledger.available("A") == 5
    ledger.reserve("o1", {"A": 5})


def test_commit_removes_units_from_stock_and_returns_total_shipped(ledger):
    ledger.reserve("o1", {"A": 2, "B": 3})
    assert ledger.commit("o1") == 5
    assert (ledger.on_hand("A"), ledger.available("A")) == (3, 3)
    assert (ledger.on_hand("B"), ledger.available("B")) == (0, 0)


@pytest.mark.parametrize("op", ["release", "commit"])
def test_unknown_or_already_closed_order_raises(ledger, op):
    ledger.reserve("o1", {"A": 1})
    getattr(ledger, op)("o1")
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("o1")


def test_low_stock_default_lists_only_sold_out_skus(ledger):
    ledger.reserve("o1", {"B": 3})
    ledger.reserve("o2", {"A": 4})
    assert ledger.low_stock() == ["B"]


def test_low_stock_threshold_is_inclusive_and_sorted(ledger):
    ledger.receive("0", 2)
    ledger.reserve("o1", {"A": 4})  # A available 1
    assert ledger.low_stock(1) == ["A"]
    assert ledger.low_stock(2) == ["0", "A"]
    assert ledger.low_stock(3) == ["0", "A", "B"]
