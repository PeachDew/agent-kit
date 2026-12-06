"""Conversion between amounts as typed ("12.50") and integer cents."""
import re

_AMOUNT = re.compile(r"^(\d+)(?:\.(\d{1,2}))?$")


def parse_amount(text: str) -> int:
    """'12.5' -> 1250. Raises ValueError for anything that is not a positive amount."""
    m = _AMOUNT.match(text.strip())
    if not m:
        raise ValueError(f"not an amount: {text!r}")
    whole, frac = m.group(1), (m.group(2) or "").ljust(2, "0")
    cents = int(whole) * 100 + int(frac)
    if cents == 0:
        raise ValueError("amount must be positive")
    return cents


def format_cents(cents: int) -> str:
    """1250 -> '12.50'."""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"
