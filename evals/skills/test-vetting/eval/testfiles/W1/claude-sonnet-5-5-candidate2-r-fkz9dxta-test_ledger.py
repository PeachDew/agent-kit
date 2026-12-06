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


@pytest.mark.parametrize(
    "qty",
    [0, -1, 1.5, True, "3", None],
    ids=["zero", "negative", "float", "bool", "str", "none"],
)
def test_receive_rejects_invalid_qty(ledger, qty):
    with pytest.raises(ValueError):
        ledger.receive("A", qty)
    assert ledger.on_hand("A") == 5


def test_unknown_sku_has_zero_stock(ledger):
    assert ledger.on_hand("Z") == 0
    assert ledger.available("Z") == 0


def test_reserve_reduces_available_but_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 2})
    assert ledger.available("A") == 3
    assert ledger.on_hand("A") == 5


def test_reserve_sums_across_orders(ledger):
    ledger.reserve("o1", {"A": 2})
    ledger.reserve("o2", {"A": 3})
    assert ledger.available("A") == 0


def test_reserve_exactly_available_succeeds(ledger):
    ledger.reserve("o1", {"A": 5})
    assert ledger.available("A") == 0


def test_reserve_one_over_available_fails_with_details(ledger):
    ledger.reserve("o1", {"A": 2})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"A": 4})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 4, 3)


def test_reserve_unstocked_sku_fails(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"Z": 1})
    assert exc.value.available == 0


def test_reserve_is_all_or_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"A": 1, "B": 99})
    assert ledger.available("A") == 5
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_reserve_reports_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"B": 99, "A": 99})
    assert exc.value.sku == "A"


def test_reserve_rejects_invalid_line_qty(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 0})


def test_reserve_rejects_duplicate_order_id(ledger):
    ledger.reserve("o1", {"A": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"B": 1})
    assert ledger.available("B") == 3


def test_reserve_rejects_empty_order(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reservation_is_independent_of_callers_dict(ledger):
    lines = {"A": 2}
    ledger.reserve("o1", lines)
    lines["A"] = 4
    assert ledger.available("A") == 3


def test_release_frees_units_and_keeps_stock(ledger):
    ledger.reserve("o1", {"A": 2, "B": 1})
    ledger.release("o1")
    assert (ledger.available("A"), ledger.available("B")) == (5, 3)
    assert ledger.on_hand("A") == 5


def test_release_twice_raises_unknown_order(ledger):
    ledger.reserve("o1", {"A": 2})
    ledger.release("o1")
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_commit_removes_units_from_stock_and_returns_total(ledger):
    ledger.reserve("o1", {"A": 2, "B": 1})
    assert ledger.commit("o1") == 3
    assert (ledger.on_hand("A"), ledger.on_hand("B")) == (3, 2)
    assert (ledger.available("A"), ledger.available("B")) == (3, 2)


def test_commit_leaves_other_orders_reserved(ledger):
    ledger.reserve("o1", {"A": 2})
    ledger.reserve("o2", {"A": 1})
    ledger.commit("o1")
    assert ledger.on_hand("A") == 3
    assert ledger.available("A") == 2


def test_commit_unknown_or_repeated_order_raises(ledger):
    with pytest.raises(UnknownOrder):
        ledger.commit("nope")
    ledger.reserve("o1", {"A": 1})
    ledger.commit("o1")
    with pytest.raises(UnknownOrder):
        ledger.commit("o1")
    assert ledger.on_hand("A") == 4


def test_low_stock_default_threshold_lists_only_sold_out(ledger):
    ledger.reserve("o1", {"B": 3})
    ledger.reserve("o2", {"A": 4})  # A has 1 left: above default threshold 0
    assert ledger.low_stock() == ["B"]


def test_low_stock_threshold_is_inclusive(ledger):
    # available: A=5, B=3
    assert ledger.low_stock(2) == []
    assert ledger.low_stock(3) == ["B"]
    assert ledger.low_stock(4) == ["B"]
    assert ledger.low_stock(5) == ["A", "B"]


def test_low_stock_counts_reserved_units_as_unavailable(ledger):
    ledger.reserve("o1", {"A": 5})
    assert ledger.low_stock() == ["A"]
    ledger.release("o1")
    assert ledger.low_stock() == []
