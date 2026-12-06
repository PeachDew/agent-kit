import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("apple", 10)
    led.receive("pear", 5)
    return led


def test_reservation_holds_units_until_released(ledger):
    ledger.reserve("o1", {"apple": 4})
    assert ledger.available("apple") == 6
    assert ledger.on_hand("apple") == 10

    ledger.release("o1")
    assert ledger.available("apple") == 10
    assert ledger.on_hand("apple") == 10


def test_commit_removes_units_from_stock(ledger):
    ledger.reserve("o1", {"apple": 4, "pear": 2})
    assert ledger.commit("o1") == 6
    assert ledger.on_hand("apple") == 6
    assert ledger.available("apple") == 6
    assert ledger.on_hand("pear") == 3


def test_holds_from_several_orders_add_up(ledger):
    ledger.reserve("o1", {"apple": 4})
    ledger.reserve("o2", {"apple": 6})
    assert ledger.available("apple") == 0
    with pytest.raises(InsufficientStock):
        ledger.reserve("o3", {"apple": 1})


def test_short_line_reserves_nothing(ledger):
    # "apple" sorts before "pear" and fits; the order must still hold nothing.
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"apple": 3, "pear": 6})
    assert ledger.available("apple") == 10
    assert ledger.available("pear") == 5
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_insufficient_stock_reports_first_short_sku_in_sorted_order(ledger):
    ledger.reserve("o1", {"apple": 7})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"pear": 9, "apple": 5})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("apple", 5, 3)


def test_reserving_unreceived_sku_fails(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"plum": 1})
    assert exc.value.available == 0


def test_hold_is_not_affected_by_later_changes_to_caller_dict(ledger):
    lines = {"apple": 4}
    ledger.reserve("o1", lines)
    lines["apple"] = 9
    assert ledger.available("apple") == 6
    assert ledger.commit("o1") == 4


def test_duplicate_order_id_rejected_and_original_hold_kept(ledger):
    ledger.reserve("o1", {"apple": 4})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"pear": 1})
    assert ledger.available("apple") == 6
    assert ledger.available("pear") == 5


def test_empty_order_rejected(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


@pytest.mark.parametrize("action", ["release", "commit"])
def test_closing_unknown_or_already_closed_order_raises(ledger, action):
    with pytest.raises(UnknownOrder):
        getattr(ledger, action)("nope")

    ledger.reserve("o1", {"apple": 1})
    getattr(ledger, action)("o1")
    with pytest.raises(UnknownOrder):
        getattr(ledger, action)("o1")


@pytest.mark.parametrize("qty", [0, -1, 1.5, True, "3", None])
def test_invalid_quantities_rejected(ledger, qty):
    with pytest.raises(ValueError):
        ledger.receive("apple", qty)
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"apple": qty})
    assert ledger.on_hand("apple") == 10
    assert ledger.available("apple") == 10


def test_low_stock_threshold_is_inclusive_and_sorted(ledger):
    ledger.receive("fig", 2)
    ledger.reserve("o1", {"pear": 5})
    assert ledger.low_stock() == ["pear"]
    assert ledger.low_stock(threshold=2) == ["fig", "pear"]
    assert ledger.low_stock(threshold=10) == ["apple", "fig", "pear"]
