"""Stock ledger with order reservations.

Stock is received per SKU. An order reserves quantities of one or more SKUs;
reserved units count against availability until the order is committed
(shipped, so the units leave stock) or released (the units become free again).
"""
from collections import Counter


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


def _valid_qty(qty):
    if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
        raise ValueError(f"quantity must be a positive int, got {qty!r}")
    return qty


class Ledger:
    def __init__(self):
        self._stock = Counter()
        self._reserved = Counter()  # sku -> units held by open orders
        self._orders = {}  # order_id -> tuple of (sku, qty)

    def receive(self, sku, qty):
        """Add qty units of sku to stock."""
        self._stock[sku] += _valid_qty(qty)

    def on_hand(self, sku):
        """Units of sku physically in stock, reserved or not."""
        return self._stock.get(sku, 0)

    def available(self, sku):
        """Units of sku that can still be reserved."""
        return self._stock.get(sku, 0) - self._reserved.get(sku, 0)

    def reserve(self, order_id, lines):
        """Reserve every line of an order, all or nothing.

        lines maps sku to quantity. If any line is short, raises
        InsufficientStock for the first short sku in sorted order and
        reserves nothing.
        """
        if order_id in self._orders:
            raise ValueError(f"order {order_id!r} already has a reservation")
        if not lines:
            raise ValueError("an order needs at least one line")
        items = []
        for sku in sorted(lines):
            qty = _valid_qty(lines[sku])
            free = self.available(sku)
            if qty > free:
                raise InsufficientStock(sku, qty, free)
            items.append((sku, qty))
        self._orders[order_id] = tuple(items)
        for sku, qty in items:
            self._reserved[sku] += qty

    def release(self, order_id):
        """Cancel a reservation; its units become available again."""
        self._close(order_id)

    def commit(self, order_id):
        """Ship a reserved order. Its units leave stock. Returns units shipped."""
        items = self._close(order_id)
        shipped = 0
        for sku, qty in items:
            self._stock[sku] -= qty
            shipped += qty
        return shipped

    def low_stock(self, threshold=0):
        """SKUs whose available units are at or below threshold, sorted.

        The default threshold of 0 lists SKUs with nothing left to reserve.
        """
        out = [s for s in self._stock if self.available(s) <= threshold]
        out.sort()
        return out

    def _close(self, order_id):
        if order_id not in self._orders:
            raise UnknownOrder(order_id)
        items = self._orders.pop(order_id)
        for sku, qty in items:
            self._reserved[sku] -= qty
        return items
