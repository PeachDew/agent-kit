import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder


def test_receive_stores_stock():
    led = Ledger()
    led.receive("apple", 3)
    led.receive("apple", 4)
    assert led._on_hand == {"apple": 7}


def test_reserve_records_hold():
    led = Ledger()
    led.receive("apple", 10)
    led.reserve("o1", {"apple": 3})
    assert led._holds == {"o1": {"apple": 3}}
    assert led.available("apple") == 7


def test_check_qty_rejects_zero():
    with pytest.raises(ValueError):
        Ledger._check_qty(0)


def test_shortage():
    led = Ledger()
    led.receive("apple", 2)
    with pytest.raises(InsufficientStock):
        led.reserve("o1", {"apple": 3})
    assert led._holds == {}


def test_commit_and_release():
    led = Ledger()
    led.receive("apple", 10)
    led.reserve("o1", {"apple": 3})
    assert led.commit("o1") == 3
    assert led.on_hand("apple") == 7
    with pytest.raises(UnknownOrder):
        led.release("o1")
