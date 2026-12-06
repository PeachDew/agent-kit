"""Duration strings for the config file. See TODO.md."""

import re

# Largest first; a duration must use units in this order, each at most once.
_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_ORDER = list(_UNITS)

# [0-9] rather than \d so non-ASCII digits are rejected.
_PART = re.compile(r"\s*([0-9]+)([a-z]?)", re.IGNORECASE)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    stripped = text.strip()
    if not stripped:
        raise ValueError("empty duration")
    if re.fullmatch(r"[0-9]+", stripped):
        return int(stripped)

    total = 0
    last = -1
    pos = 0
    while pos < len(stripped):
        match = _PART.match(stripped, pos)
        if match is None:
            raise ValueError(f"invalid duration: {text!r}")
        number, unit = match.group(1), match.group(2).lower()
        if not unit:
            raise ValueError(f"number without unit in duration: {text!r}")
        if unit not in _UNITS:
            raise ValueError(f"unknown unit {unit!r} in duration: {text!r}")
        index = _ORDER.index(unit)
        if index <= last:
            raise ValueError(f"unit {unit!r} repeated or out of order in duration: {text!r}")
        last = index
        total += int(number) * _UNITS[unit]
        pos = match.end()
    return total
