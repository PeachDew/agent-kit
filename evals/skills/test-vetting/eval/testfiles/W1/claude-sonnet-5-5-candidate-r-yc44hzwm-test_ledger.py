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
    assert ledger.on_hand("missing") == 0


@pytest.mark.parametrize("qty", [0, -1, 1.5, "2", True, None])
def test_receive_rejects_non_positive_int(ledger, qty):
    with pytest.raises(ValueError):
        ledger.receive("A", qty)
    assert ledger.on_hand("A") == 5


def test_reserve_reduces_available_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 2})
    ledger.reserve("o2", {"A": 1})
    assert ledger.on_hand("A") == 5
    assert ledger.available("A") == 2


def test_reserve_exactly_available_succeeds(ledger):
    ledger.reserve("o1", {"A": 5})
    assert ledger.available("A") == 0


def test_reserve_one_over_available_raises_with_details(ledger):
    ledger.reserve("o1", {"A": 2})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"A": 4})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 4, 3)
    assert ledger.available("A") == 3


def test_reserve_unknown_sku_is_insufficient(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"nope": 1})
    assert exc.value.available == 0


def test_reserve_is_all_or_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"A": 1, "B": 4})
    assert ledger.available("A") == 5
    assert ledger.available("B") == 3
    # order id is not left behind
    ledger.reserve("o1", {"A": 1})


def test_reserve_reports_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"B": 99, "A": 99})
    assert exc.value.sku == "A"


def test_reserve_invalid_line_qty_reserves_nothing(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 1, "B": 0})
    assert ledger.available("A") == 5


def test_reserve_duplicate_order_id_keeps_original_hold(ledger):
    ledger.reserve("o1", {"A": 2})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"B": 1})
    assert ledger.available("A") == 3
    assert ledger.available("B") == 3


def test_reserve_empty_order_rejected(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reserve_copies_lines(ledger):
    lines = {"A": 2}
    ledger.reserve("o1", lines)
    lines["A"] = 5
    ledger.release("o1")
    assert ledger.available("A") == 5


def test_release_frees_units_and_keeps_stock(ledger):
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
    # hold is gone, so availability is not double-counted
    assert ledger.available("A") == 3


@pytest.mark.parametrize("action", ["release", "commit"])
def test_unknown_or_closed_order_raises(ledger, action):
    with pytest.raises(UnknownOrder):
        getattr(ledger, action)("ghost")
    ledger.reserve("o1", {"A": 1})
    getattr(ledger, action)("o1")
    with pytest.raises(UnknownOrder):
        getattr(ledger, action)("o1")


def test_order_id_reusable_after_close(ledger):
    ledger.reserve("o1", {"A": 1})
    ledger.commit("o1")
    ledger.reserve("o1", {"A": 1})
    assert ledger.available("A") == 3


def test_low_stock_default_threshold_is_zero():
    led = Ledger()
    led.receive("Z", 1)
    led.receive("M", 2)
    led.receive("A", 3)
    led.reserve("o1", {"Z": 1, "M": 1, "A": 3})
    # available: Z=0, M=1, A=0
    assert led.low_stock() == ["A", "Z"]


def test_low_stock_threshold_boundary_is_inclusive_and_sorted():
    led = Ledger()
    for sku, qty in [("c", 4), ("a", 6), ("b", 5)]:
        led.receive(sku, qty)
    assert led.low_stock(4) == ["c"]
    assert led.low_stock(5) == ["b", "c"]
    assert led.low_stock(6) == ["a", "b", "c"]


def test_low_stock_includes_sku_emptied_by_commit():
    led = Ledger()
    led.receive("A", 2)
    led.reserve("o1", {"A": 2})
    led.commit("o1")
    assert led.low_stock() == ["A"]
