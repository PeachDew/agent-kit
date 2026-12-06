import pytest

from ledger import InsufficientStock, Ledger, UnknownOrder

BAD_QTYS = [
    pytest.param(0, id="zero"),
    pytest.param(-1, id="negative"),
    pytest.param(True, id="bool"),
    pytest.param(1.0, id="float"),
]


def stocked(**skus):
    ledger = Ledger()
    for sku, qty in skus.items():
        ledger.receive(sku, qty)
    return ledger


def test_receive_accumulates_per_sku():
    ledger = stocked(a=3)
    ledger.receive("a", 4)
    ledger.receive("b", 1)
    assert (ledger.on_hand("a"), ledger.on_hand("b")) == (7, 1)


def test_unknown_sku_has_zero_stock():
    ledger = Ledger()
    assert (ledger.on_hand("x"), ledger.available("x")) == (0, 0)


@pytest.mark.parametrize("qty", BAD_QTYS)
def test_receive_rejects_bad_quantity(qty):
    ledger = stocked(a=2)
    with pytest.raises(ValueError):
        ledger.receive("a", qty)
    assert ledger.on_hand("a") == 2


def test_reserve_reduces_available_but_not_on_hand():
    ledger = stocked(a=5)
    ledger.reserve("o1", {"a": 2})
    assert (ledger.on_hand("a"), ledger.available("a")) == (5, 3)


def test_reserve_exactly_available_succeeds():
    ledger = stocked(a=5)
    ledger.reserve("o1", {"a": 5})
    assert ledger.available("a") == 0


def test_reserve_one_over_available_raises_with_details():
    ledger = stocked(a=5)
    ledger.reserve("o1", {"a": 2})
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o2", {"a": 4})
    assert (exc.value.sku, exc.value.requested, exc.value.available) == ("a", 4, 3)
    assert ledger.available("a") == 3


def test_reserve_unstocked_sku_raises_with_zero_available():
    ledger = Ledger()
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"ghost": 1})
    assert exc.value.available == 0


def test_reserve_is_all_or_nothing_and_reports_first_short_sku_sorted():
    ledger = stocked(a=5, b=1, c=1)
    with pytest.raises(InsufficientStock) as exc:
        ledger.reserve("o1", {"c": 2, "b": 2, "a": 1})
    assert exc.value.sku == "b"
    assert ledger.available("a") == 5
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_reserve_invalid_quantity_reserves_nothing():
    ledger = stocked(a=5, b=5)
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"a": 1, "b": 0})
    assert ledger.available("a") == 5


def test_reserve_duplicate_order_id_keeps_original_hold():
    ledger = stocked(a=5)
    ledger.reserve("o1", {"a": 2})
    with pytest.raises(ValueError):
        ledger.reserve("o1", {"a": 1})
    assert ledger.available("a") == 3


def test_reserve_empty_order_raises():
    with pytest.raises(ValueError):
        stocked(a=1).reserve("o1", {})


def test_reserve_does_not_alias_callers_dict():
    ledger = stocked(a=5)
    lines = {"a": 2}
    ledger.reserve("o1", lines)
    lines["a"] = 5
    assert ledger.commit("o1") == 2


def test_release_frees_units_and_closes_order():
    ledger = stocked(a=5)
    ledger.reserve("o1", {"a": 5})
    ledger.release("o1")
    assert ledger.available("a") == 5
    with pytest.raises(UnknownOrder):
        ledger.release("o1")


def test_commit_removes_units_from_stock_and_returns_count():
    ledger = stocked(a=5, b=4)
    ledger.reserve("o1", {"a": 2, "b": 3})
    assert ledger.commit("o1") == 5
    assert (ledger.on_hand("a"), ledger.on_hand("b")) == (3, 1)
    # the hold is gone, so availability equals what is left in stock
    assert (ledger.available("a"), ledger.available("b")) == (3, 1)


def test_commit_unknown_or_repeated_order_raises_without_changing_stock():
    ledger = stocked(a=5)
    ledger.reserve("o1", {"a": 2})
    ledger.commit("o1")
    with pytest.raises(UnknownOrder):
        ledger.commit("o1")
    with pytest.raises(UnknownOrder):
        ledger.commit("nope")
    assert ledger.on_hand("a") == 3


def test_low_stock_threshold_boundary_and_sorted():
    ledger = stocked(z=4, a=5, m=6)
    ledger.reserve("o1", {"z": 1, "a": 1, "m": 1})  # available: z=3, a=4, m=5
    assert ledger.low_stock(4) == ["a", "z"]  # a at the threshold is included, m above is not


def test_low_stock_default_lists_only_fully_reserved_skus():
    ledger = stocked(a=2, b=2)
    ledger.reserve("o1", {"a": 2, "b": 1})
    assert ledger.low_stock() == ["a"]


def test_low_stock_ignores_skus_never_received():
    ledger = stocked(a=1)
    with pytest.raises(InsufficientStock):
        ledger.reserve("o1", {"ghost": 1})
    assert ledger.low_stock(10) == ["a"]
