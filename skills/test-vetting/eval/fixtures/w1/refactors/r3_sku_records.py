"""Stock ledger with order reservations.

Stock is received per SKU. An order reserves quantities of one or more SKUs;
reserved units count against availability until the order is committed
(shipped, so the units leave stock) or released (the units become free again).
"""
from dataclasses import dataclass, field


class LedgerError(Exception):
    """Base class for ledger errors."""


class InsufficientStock(LedgerError):
    def __init__(self, sku, requested, available):
        super().__init__(f"{sku}: requested {requested}, available {available}")
        self.sku = sku
        self.requested = requested
        self.available = available


class UnknownOrder(LedgerError):
    """Raised when an order has no open reservation."""


@dataclass
class _Item:
    on_hand: int = 0
    holds: dict = field(default_factory=dict)  # order_id -> qty

    @property
    def free(self):
        return self.on_hand - sum(self.holds.values())


class Ledger:
    def __init__(self):
        self._items = {}
        self._open = {}  # order_id -> sorted list of skus

    def _item(self, sku):
        return self._items.get(sku) or _Item()

    def receive(self, sku, qty):
        """Add qty units of sku to stock."""
        _require_positive(qty)
        self._items.setdefault(sku, _Item()).on_hand += qty

    def on_hand(self, sku):
        """Units of sku physically in stock, reserved or not."""
        return self._item(sku).on_hand

    def available(self, sku):
        """Units of sku that can still be reserved."""
        return self._item(sku).free

    def reserve(self, order_id, lines):
        """Reserve every line of an order, all or nothing.

        lines maps sku to quantity. If any line is short, raises
        InsufficientStock for the first short sku in sorted order and
        reserves nothing.
        """
        if order_id in self._open:
            raise ValueError(f"order {order_id!r} already has a reservation")
        if not lines:
            raise ValueError("an order needs at least one line")
        skus = sorted(lines)
        for sku in skus:
            _require_positive(lines[sku])
            free = self.available(sku)
            if lines[sku] > free:
                raise InsufficientStock(sku, lines[sku], free)
        for sku in skus:
            self._items.setdefault(sku, _Item()).holds[order_id] = lines[sku]
        self._open[order_id] = skus

    def commit(self, order_id):
        """Ship a reserved order. Its units leave stock. Returns units shipped."""
        total = 0
        for sku in self._unhold(order_id):
            item = self._items[sku]
            qty = item.holds.pop(order_id)
            item.on_hand -= qty
            total += qty
        return total

    def release(self, order_id):
        """Cancel a reservation; its units become available again."""
        for sku in self._unhold(order_id):
            del self._items[sku].holds[order_id]

    def low_stock(self, threshold=0):
        """SKUs whose available units are at or below threshold, sorted.

        The default threshold of 0 lists SKUs with nothing left to reserve.
        """
        return sorted(sku for sku, item in self._items.items() if item.free <= threshold)

    def _unhold(self, order_id):
        try:
            return self._open.pop(order_id)
        except KeyError:
            raise UnknownOrder(order_id) from None


def _require_positive(qty):
    if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
        raise ValueError(f"quantity must be a positive int, got {qty!r}")
