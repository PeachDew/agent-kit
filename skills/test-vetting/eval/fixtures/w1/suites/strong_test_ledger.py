import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


@pytest.fixture
def ledger():
    led = Ledger()
    led.receive("apple", 10)
    led.receive("pear", 4)
    return led


def test_receive_accumulates():
    led = Ledger()
    led.receive("apple", 3)
    led.receive("apple", 4)
    assert led.on_hand("apple") == 7


def test_unknown_sku_has_nothing():
    assert Ledger().available("kiwi") == 0
    assert Ledger().on_hand("kiwi") == 0


@pytest.mark.parametrize("qty", [0, -1, 1.5, True, "3"])
def test_receive_rejects_bad_quantity(qty):
    with pytest.raises(ValueError):
        Ledger().receive("apple", qty)


@pytest.mark.parametrize("qty", [0, -2])
def test_reserve_rejects_bad_quantity(ledger, qty):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"apple": qty})


def test_reserve_reduces_available_not_on_hand(ledger):
    ledger.reserve("o1", {"apple": 3})
    assert (ledger.available("apple"), ledger.on_hand("apple")) == (7, 10)


def test_reserve_exactly_available_succeeds(ledger):
    ledger.reserve("o1", {"apple": 10})
    assert ledger.available("apple") == 0


def test_shortage_raises_with_details(ledger):
    ledger.reserve("o1", {"apple": 8})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"apple": 3})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("apple", 3, 2)


def test_shortage_reserves_nothing(ledger):
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"apple": 2, "pear": 5})
    assert (ledger.available("apple"), ledger.available("pear")) == (10, 4)
    ledger.reserve("o1", {"apple": 1})


def test_duplicate_order_rejected(ledger):
    ledger.reserve("o1", {"apple": 1})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"pear": 1})
    assert ledger.available("pear") == 4


def test_empty_order_rejected(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_release_frees_units(ledger):
    ledger.reserve("o1", {"apple": 3})
    ledger.release("o1")
    assert ledger.available("apple") == 10


@pytest.mark.parametrize("action", ["release", "commit"])
def test_unknown_order_raises(ledger, action):
    with pytest.raises(UnknownOrder):
        getattr(ledger, action)("nope")


def test_commit_removes_units_from_stock(ledger):
    ledger.reserve("o1", {"apple": 3, "pear": 1})
    shipped = ledger.commit("o1")
    assert shipped == 4
    assert (ledger.on_hand("apple"), ledger.available("apple")) == (7, 7)


def test_low_stock_threshold_is_inclusive(ledger):
    ledger.reserve("o1", {"apple": 6})
    assert ledger.low_stock(4) == ["apple", "pear"]


def test_low_stock_default_lists_sold_out(ledger):
    ledger.reserve("o1", {"pear": 4})
    ledger.reserve("o2", {"apple": 9})
    assert ledger.low_stock() == ["pear"]
