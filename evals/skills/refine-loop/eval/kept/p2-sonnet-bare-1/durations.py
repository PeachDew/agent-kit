"""Duration strings for the config file. See TODO.md."""

import re

_SECONDS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_ORDER = "dhms"
_PART = re.compile(r"(\d+)([a-z])\s*", re.ASCII)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    s = text.strip(" ").lower()
    if not s:
        raise ValueError("empty duration")
    if re.fullmatch(r"[0-9]+", s):
        return int(s)
    total = 0
    pos = 0
    last = -1
    while pos < len(s):
        m = _PART.match(s, pos)
        if not m:
            raise ValueError(f"invalid duration: {text!r}")
        unit = m.group(2)
        if unit not in _SECONDS:
            raise ValueError(f"unknown unit {unit!r} in {text!r}")
        idx = _ORDER.index(unit)
        if idx <= last:
            raise ValueError(f"unit {unit!r} repeated or out of order in {text!r}")
        last = idx
        total += int(m.group(1)) * _SECONDS[unit]
        pos = m.end()
    return total
