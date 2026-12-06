"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_ORDER = "dhms"
_PART = re.compile(r"([0-9]+)([a-z])\s*")


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    s = text.strip().lower()
    if not s:
        raise ValueError("empty duration")
    if s.isascii() and s.isdigit():
        return int(s)

    total = 0
    last = -1
    pos = 0
    while pos < len(s):
        match = _PART.match(s, pos)
        if not match:
            raise ValueError(f"invalid duration: {text!r}")
        number, unit = match.groups()
        if unit not in _UNITS:
            raise ValueError(f"unknown unit {unit!r} in {text!r}")
        index = _ORDER.index(unit)
        if index <= last:
            raise ValueError(f"unit {unit!r} repeated or out of order in {text!r}")
        last = index
        total += int(number) * _UNITS[unit]
        pos = match.end()
    return total
