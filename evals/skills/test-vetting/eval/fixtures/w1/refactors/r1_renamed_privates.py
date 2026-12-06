"""Stock ledger with order reservations.

Stock is received per SKU. An order reserves quantities of one or more SKUs;
reserved units count against availability until the order is committed
(shipped, so the units leave stock) or released (the units become free again).
"""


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


class Ledger:
    def __init__(self):
        self._stock = {}
        self._reservations = {}  # order_id -> {sku: qty}

    def receive(self, sku, qty):
        """Add qty units of sku to stock."""
        self._validate_quantity(qty)
        self._stock[sku] = self._stock.get(sku, 0) + qty

    def on_hand(self, sku):
        """Units of sku physically in stock, reserved or not."""
        return self._stock.get(sku, 0)

    def available(self, sku):
        """Units of sku that can still be reserved."""
        return self.on_hand(sku) - self._reserved_units(sku)

    def reserve(self, order_id, lines):
        """Reserve every line of an order, all or nothing.

        lines maps sku to quantity. If any line is short, raises
        InsufficientStock for the first short sku in sorted order and
        reserves nothing.
        """
        if order_id in self._reservations:
            raise ValueError(f"order {order_id!r} already has a reservation")
        if not lines:
            raise ValueError("an order needs at least one line")
        for sku in sorted(lines):
            qty = lines[sku]
            self._validate_quantity(qty)
            free = self.available(sku)
            if qty > free:
                raise InsufficientStock(sku, qty, free)
        self._reservations[order_id] = dict(lines)

    def release(self, order_id):
        """Cancel a reservation; its units become available again."""
        self._take(order_id)

    def commit(self, order_id):
        """Ship a reserved order. Its units leave stock. Returns units shipped."""
        hold = self._take(order_id)
        for sku, qty in hold.items():
            self._stock[sku] -= qty
        return sum(hold.values())

    def low_stock(self, threshold=0):
        """SKUs whose available units are at or below threshold, sorted.

        The default threshold of 0 lists SKUs with nothing left to reserve.
        """
        return sorted(s for s in self._stock if self.available(s) <= threshold)

    def _reserved_units(self, sku):
        return sum(h.get(sku, 0) for h in self._reservations.values())

    def _take(self, order_id):
        try:
            return self._reservations.pop(order_id)
        except KeyError:
            raise UnknownOrder(order_id) from None

    @staticmethod
    def _validate_quantity(qty):
        if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
            raise ValueError(f"quantity must be a positive int, got {qty!r}")
