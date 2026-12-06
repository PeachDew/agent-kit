"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_PART = re.compile(r"(\d+)([a-z])\s*")


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    s = text.strip().lower()
    if not s:
        raise ValueError("empty duration")
    if s.isdigit():
        return int(s)
    total = 0
    pos = 0
    last_rank = -1
    order = list(_UNITS)
    while pos < len(s):
        m = _PART.match(s, pos)
        if not m:
            raise ValueError(f"invalid duration: {text!r}")
        number, unit = m.groups()
        if unit not in _UNITS:
            raise ValueError(f"unknown unit {unit!r} in {text!r}")
        rank = order.index(unit)
        if rank <= last_rank:
            raise ValueError(f"unit {unit!r} repeated or out of order in {text!r}")
        last_rank = rank
        total += int(number) * _UNITS[unit]
        pos = m.end()
    return total
