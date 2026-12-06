from ledger import Ledger


def test_receive():
    led = Ledger()
    led.receive("apple", 10)
    assert led.on_hand("apple")


def test_reserve():
    led = Ledger()
    led.receive("apple", 10)
    led.reserve("o1", {"apple": 2})
    assert led.available("apple")


def test_commit():
    led = Ledger()
    led.receive("apple", 10)
    led.reserve("o1", {"apple": 2})
    assert led.commit("o1")


def test_low_stock():
    led = Ledger()
    led.receive("apple", 1)
    assert led.low_stock(5)
