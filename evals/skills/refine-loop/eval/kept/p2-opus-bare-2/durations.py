"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_ORDER = "dhms"
_PART = re.compile(r"([0-9]+)([a-zA-Z]?) *")


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    s = text.strip(" ")
    if not s:
        raise ValueError(f"empty duration: {text!r}")
    if re.fullmatch(r"[0-9]+", s):
        return int(s)
    total = 0
    last = -1
    pos = 0
    while pos < len(s):
        m = _PART.match(s, pos)
        if not m or not m.group(2):
            raise ValueError(f"invalid duration: {text!r}")
        unit = m.group(2).lower()
        if unit not in _UNITS:
            raise ValueError(f"unknown unit {m.group(2)!r} in {text!r}")
        idx = _ORDER.index(unit)
        if idx <= last:
            raise ValueError(f"unit {unit!r} repeated or out of order in {text!r}")
        last = idx
        total += int(m.group(1)) * _UNITS[unit]
        pos = m.end()
    return total
