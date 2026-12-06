import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("apple", 5)
    led.receive("pear", 3)
    return led


def test_receive_accumulates_per_sku():
    led = Ledger()
    led.receive("apple", 2)
    led.receive("apple", 3)
    assert led.on_hand("apple") == 5


@pytest.mark.parametrize(
    "qty",
    [
        0,
        -1,
        1.0,
        "1",
        pytest.param(True, id="bool-is-not-a-quantity"),
    ],
)
def test_receive_rejects_non_positive_int(qty):
    led = Ledger()
    with pytest.raises(ValueError):
        led.receive("apple", qty)
    assert led.on_hand("apple") == 0


def test_reserve_reduces_available_but_not_on_hand(ledger):
    ledger.reserve("o1", {"apple": 2})
    assert (ledger.available("apple"), ledger.on_hand("apple")) == (3, 5)


def test_available_subtracts_holds_from_all_orders(ledger):
    ledger.reserve("o1", {"apple": 2})
    ledger.reserve("o2", {"apple": 1})
    assert ledger.available("apple") == 2


def test_reserve_exactly_available_succeeds(ledger):
    ledger.reserve("o1", {"apple": 5})
    assert ledger.available("apple") == 0


def test_reserve_one_over_available_raises_with_details(ledger):
    ledger.reserve("o1", {"apple": 2})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"apple": 4})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("apple", 4, 3)


def test_reserve_unknown_sku_is_insufficient():
    with pytest.raises(InsufficientStock):
        Ledger().reserve("o1", {"ghost": 1})


def test_reserve_short_line_reserves_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"apple": 1, "pear": 4})
    assert ledger.available("apple") == 5


def test_reserve_reports_first_short_sku_in_sorted_order(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"pear": 9, "apple": 9})
    assert exc.value.sku == "apple"


def test_reserve_invalid_qty_reserves_nothing(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"apple": 1, "pear": 0})
    assert ledger.available("apple") == 5


def test_reserve_rejects_duplicate_order_id(ledger):
    ledger.reserve("o1", {"apple": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"pear": 1})
    assert ledger.available("pear") == 3


def test_reserve_rejects_empty_order(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reserve_is_unaffected_by_later_changes_to_lines(ledger):
    lines = {"apple": 2}
    ledger.reserve("o1", lines)
    lines["apple"] = 5
    assert ledger.available("apple") == 3


def test_release_frees_units_without_changing_on_hand(ledger):
    ledger.reserve("o1", {"apple": 2, "pear": 1})
    ledger.release("o1")
    assert (ledger.available("apple"), ledger.available("pear"), ledger.on_hand("apple")) == (5, 3, 5)


def test_commit_removes_units_from_stock_and_returns_total(ledger):
    ledger.reserve("o1", {"apple": 2, "pear": 1})
    shipped = ledger.commit("o1")
    assert shipped == 3
    assert (ledger.on_hand("apple"), ledger.available("apple")) == (3, 3)
    assert (ledger.on_hand("pear"), ledger.available("pear")) == (2, 2)


@pytest.mark.parametrize("action", ["release", "commit"])
def test_closing_unknown_order_raises(ledger, action):
    with pytest.raises(UnknownOrder):
        getattr(ledger, action)("nope")


@pytest.mark.parametrize("first", ["release", "commit"])
def test_order_cannot_be_closed_twice(ledger, first):
    ledger.reserve("o1", {"apple": 2})
    getattr(ledger, first)("o1")
    with pytest.raises(UnknownOrder):
        ledger.commit("o1")


@pytest.mark.parametrize(
    "threshold, expected",
    [
        (1, ["pear"]),   # pear available == 1: at threshold, included
        (0, []),         # pear available 1 > 0
        (2, ["pear"]),   # apple available 3 > 2
        (3, ["apple", "pear"]),
    ],
)
def test_low_stock_threshold_is_inclusive_and_uses_available(ledger, threshold, expected):
    ledger.reserve("o1", {"apple": 2, "pear": 2})
    assert ledger.low_stock(threshold) == expected


def test_low_stock_default_lists_only_fully_reserved_skus(ledger):
    ledger.reserve("o1", {"pear": 3, "apple": 4})
    assert ledger.low_stock() == ["pear"]
