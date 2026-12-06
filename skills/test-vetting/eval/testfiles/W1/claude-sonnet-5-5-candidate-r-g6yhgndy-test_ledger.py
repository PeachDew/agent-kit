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
    [0, -1, 1.5, "2", True, None],
    ids=["zero", "negative", "float", "str", "bool", "none"],
)
def test_receive_rejects_bad_quantity_and_leaves_stock(ledger, qty):
    with pytest.raises(ValueError):
        ledger.receive("A", qty)
    assert ledger.on_hand("A") == 5


def test_unknown_sku_has_zero_stock(ledger):
    assert ledger.on_hand("Z") == 0
    assert ledger.available("Z") == 0


def test_reserve_reduces_available_not_on_hand(ledger):
    ledger.reserve("o1", {"A": 2})
    ledger.reserve("o2", {"A": 1})
    assert ledger.available("A") == 2
    assert ledger.on_hand("A") == 5


def test_reserve_exactly_available_succeeds(ledger):
    ledger.reserve("o1", {"A": 5})
    assert ledger.available("A") == 0


def test_reserve_one_over_available_fails_with_details(ledger):
    ledger.reserve("o1", {"A": 2})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"A": 4})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("A", 4, 3)


def test_reserve_unknown_sku_fails(ledger):
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"Z": 1})
    assert exc.value.available == 0


def test_reserve_is_all_or_nothing_and_reports_first_short_sku_sorted(ledger):
    # B and C are both short; A is fine. Insertion order puts C first.
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"C": 1, "B": 9, "A": 1})
    assert exc.value.sku == "B"
    assert ledger.available("A") == 5
    assert ledger.available("B") == 3
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_reserve_invalid_line_quantity_reserves_nothing(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"A": 1, "B": 0})
    assert ledger.available("A") == 5


def test_reserve_rejects_duplicate_order_id_and_keeps_first(ledger):
    ledger.reserve("o1", {"A": 2})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"B": 1})
    assert ledger.available("A") == 3
    assert ledger.available("B") == 3


def test_reserve_rejects_empty_order(ledger):
    with pytest.raises(ValueError):
        ledger.reserve("o1", {})


def test_reserve_is_not_affected_by_later_mutation_of_lines(ledger):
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


def test_release_twice_raises(ledger):
    ledger.reserve("o1", {"A": 2})
    ledger.release("o1")
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_commit_removes_units_from_stock_and_returns_total(ledger):
    ledger.reserve("o1", {"A": 2, "B": 3})
    assert ledger.commit("o1") == 5
    assert ledger.on_hand("A") == 3
    assert ledger.on_hand("B") == 0
    # Hold is gone: availability equals remaining stock, not stock minus hold.
    assert ledger.available("A") == 3


def test_commit_unknown_or_repeated_raises_without_changing_stock(ledger):
    with pytest.raises(UnknownOrder):
        ledger.commit("nope")
    ledger.reserve("o1", {"A": 2})
    ledger.commit("o1")
    with pytest.raises(UnknownOrder):
        ledger.commit("o1")
    assert ledger.on_hand("A") == 3


def test_low_stock_default_threshold_lists_only_sold_out_skus(ledger):
    ledger.reserve("o1", {"B": 3})  # B available 0, A available 5
    assert ledger.low_stock() == ["B"]


def test_low_stock_threshold_is_inclusive(ledger):
    ledger.reserve("o1", {"A": 2})  # A available 3, B available 3
    ledger.reserve("o2", {"B": 1})  # B available 2
    assert ledger.low_stock(1) == []
    assert ledger.low_stock(2) == ["B"]
    assert ledger.low_stock(3) == ["A", "B"]


def test_low_stock_is_sorted():
    led = Ledger()
    for sku in ("c", "a", "b"):
        led.receive(sku, 1)
    assert led.low_stock(1) == ["a", "b", "c"]
