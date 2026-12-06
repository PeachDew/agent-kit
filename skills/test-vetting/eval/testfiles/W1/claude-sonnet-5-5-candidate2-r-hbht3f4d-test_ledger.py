import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("A", 5)
    led.receive("B", 3)
    return led


def test_receive_accumulates_per_sku(ledger):
    ledger.receive("A", 2)
    assert ledger.on_hand("A") == 7
    assert ledger.on_hand("B") == 3


@pytest.mark.parametrize(
    "qty",
    [0, -1, 1.5, "2", True, None],
)
def test_receive_rejects_invalid_qty(qty):
    led = Ledger()
    with pytest.raises(ValueError):
        led.receive("A", qty)
    assert led.on_hand("A") == 0


def test_unknown_sku_has_zero_stock():
    led = Ledger()
    assert led.on_hand("X") == 0
    assert led.available("X") == 0


def test_reserve_reduces_available_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 2})
    assert ledger.available("A") == 3
    assert ledger.on_hand("A") == 5


def test_reserve_exactly_available_succeeds(ledger):
    ledger.reserve("o1", {"A": 5})
    assert ledger.available("A") == 0


def test_reserve_one_over_available_raises_with_details(ledger):
    ledger.reserve("o1", {"A": 2})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"A": 4})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 4, 3)


def test_reserve_is_all_or_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"A": 1, "B": 99})
    assert ledger.available("A") == 5
    # the failed order id is not left behind
    ledger.reserve("o1", {"A": 1})


def test_reserve_reports_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"B": 99, "A": 99})
    assert exc.value.sku == "A"


def test_reserve_unknown_sku_is_insufficient(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"X": 1})
    assert exc.value.available == 0


def test_reserve_duplicate_order_id_rejected(ledger):
    ledger.reserve("o1", {"A": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"B": 1})
    assert ledger.available("B") == 3


def test_reserve_empty_order_rejected(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


@pytest.mark.parametrize("qty", [0, -1, True])
def test_reserve_rejects_invalid_qty(ledger, qty):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": qty})


def test_reserve_copies_lines(ledger):
    lines = {"A": 2}
    ledger.reserve("o1", lines)
    lines["A"] = 5
    assert ledger.available("A") == 3


def test_release_frees_units(ledger):
    ledger.reserve("o1", {"A": 2, "B": 1})
    ledger.release("o1")
    assert ledger.available("A") == 5
    assert ledger.available("B") == 3
    assert ledger.on_hand("A") == 5


def test_commit_removes_units_from_stock_and_returns_total(ledger):
    ledger.reserve("o1", {"A": 2, "B": 1})
    assert ledger.commit("o1") == 3
    assert ledger.on_hand("A") == 3
    assert ledger.on_hand("B") == 2
    assert ledger.available("A") == 3


@pytest.mark.parametrize("op", ["release", "commit"])
def test_closed_order_cannot_be_closed_again(ledger, op):
    ledger.reserve("o1", {"A": 1})
    getattr(ledger, op)("o1")
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("o1")


@pytest.mark.parametrize("op", ["release", "commit"])
def test_unknown_order_raises(ledger, op):
    with pytest.raises(UnknownOrder):
        getattr(ledger, op)("nope")


def test_order_id_reusable_after_close(ledger):
    ledger.reserve("o1", {"A": 1})
    ledger.release("o1")
    ledger.reserve("o1", {"A": 1})


def test_low_stock_default_threshold_lists_only_sold_out(ledger):
    ledger.reserve("o1", {"B": 3})
    assert ledger.low_stock() == ["B"]


def test_low_stock_threshold_is_inclusive_and_sorted(ledger):
    ledger.reserve("o1", {"A": 2})  # A available 3, B available 3
    assert ledger.low_stock(2) == []
    assert ledger.low_stock(3) == ["A", "B"]


def test_low_stock_counts_reservations_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 5})
    assert ledger.low_stock() == ["A"]
    ledger.release("o1")
    assert ledger.low_stock() == []
