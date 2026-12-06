import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("a", 5)
    led.receive("b", 5)
    return led


def test_receive_accumulates(ledger):
    ledger.receive("a", 3)
    assert ledger.on_hand("a") == 8


@pytest.mark.parametrize("qty", [0, -1, 1.5, "3", True, None])
def test_receive_rejects_non_positive_int(ledger, qty):
    with pytest.raises(ValueError):
        ledger.receive("a", qty)
    assert ledger.on_hand("a") == 5


def test_unknown_sku_has_zero_stock(ledger):
    assert ledger.on_hand("zzz") == 0
    assert ledger.available("zzz") == 0


def test_reserve_reduces_available_not_on_hand(ledger):
    ledger.reserve("o1", {"a": 2})
    assert ledger.on_hand("a") == 5
    assert ledger.available("a") == 3


def test_reserve_exact_available_succeeds_and_one_more_fails(ledger):
    ledger.reserve("o1", {"a": 5})
    assert ledger.available("a") == 0
    with pytest.raises(InsufficientStock):
        ledger.reserve("o2", {"a": 1})


def test_reserve_counts_other_orders_holds(ledger):
    ledger.reserve("o1", {"a": 3})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"a": 3})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("a", 3, 2)


def test_reserve_is_all_or_nothing_and_reports_first_short_sku_sorted(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"b": 99, "a": 1, "c": 1})
    assert exc.value.sku == "b"
    assert ledger.available("a") == 5
    assert ledger.available("b") == 5
    # order id was not recorded
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_reserve_unknown_sku_is_insufficient(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"zzz": 1})
    assert exc.value.available == 0


def test_reserve_duplicate_order_id_rejected_and_keeps_original(ledger):
    ledger.reserve("o1", {"a": 2})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"b": 1})
    assert ledger.available("a") == 3
    assert ledger.available("b") == 5


def test_reserve_empty_order_rejected(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reserve_invalid_line_qty_reserves_nothing(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"a": 1, "b": 0})
    assert ledger.available("a") == 5


def test_reserve_does_not_alias_callers_dict(ledger):
    lines = {"a": 2}
    ledger.reserve("o1", lines)
    lines["a"] = 5
    assert ledger.available("a") == 3


def test_release_makes_units_available_again(ledger):
    ledger.reserve("o1", {"a": 2, "b": 1})
    ledger.release("o1")
    assert ledger.available("a") == 5
    assert ledger.available("b") == 5
    assert ledger.on_hand("a") == 5


def test_release_twice_raises(ledger):
    ledger.reserve("o1", {"a": 2})
    ledger.release("o1")
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_released_order_id_can_be_reused(ledger):
    ledger.reserve("o1", {"a": 2})
    ledger.release("o1")
    ledger.reserve("o1", {"a": 5})
    assert ledger.available("a") == 0


def test_commit_removes_units_from_stock_and_returns_total(ledger):
    ledger.reserve("o1", {"a": 2, "b": 3})
    assert ledger.commit("o1") == 5
    assert ledger.on_hand("a") == 3
    assert ledger.on_hand("b") == 2
    # hold is gone, so availability matches stock (units not freed twice)
    assert ledger.available("a") == 3
    assert ledger.available("b") == 2


def test_commit_unknown_or_repeated_order_raises_without_changing_stock(ledger):
    ledger.reserve("o1", {"a": 2})
    ledger.commit("o1")
    with pytest.raises(UnknownOrder):
        ledger.commit("o1")
    with pytest.raises(UnknownOrder):
        ledger.commit("nope")
    assert ledger.on_hand("a") == 3


def test_commit_leaves_other_orders_holds_intact(ledger):
    ledger.reserve("o1", {"a": 2})
    ledger.reserve("o2", {"a": 2})
    ledger.commit("o1")
    assert ledger.on_hand("a") == 3
    assert ledger.available("a") == 1


def test_low_stock_default_threshold_is_zero():
    led = Ledger()
    led.receive("empty", 2)
    led.receive("one", 1)
    led.reserve("o1", {"empty": 2})
    assert led.low_stock() == ["empty"]


def test_low_stock_threshold_boundary_is_inclusive_and_sorted():
    led = Ledger()
    led.receive("z", 4)
    led.receive("y", 5)
    led.receive("x", 6)
    led.receive("w", 5)
    assert led.low_stock(5) == ["w", "y", "z"]


def test_low_stock_uses_available_not_on_hand(ledger):
    ledger.reserve("o1", {"a": 4})
    assert ledger.low_stock(1) == ["a"]
    ledger.release("o1")
    assert ledger.low_stock(1) == []


def test_low_stock_lists_sku_that_shipped_out():
    led = Ledger()
    led.receive("a", 2)
    led.reserve("o1", {"a": 2})
    led.commit("o1")
    assert led.low_stock() == ["a"]
