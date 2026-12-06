"""Duration strings for the config file. See TODO.md."""

import re

_UNIT_SECONDS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_UNIT_ORDER = "dhms"
# One part: ASCII digits, then a single letter, then optional spaces.
# [0-9] rather than \d so that non-ASCII digits are rejected.
_PART = re.compile(r"([0-9]+)([a-z]) *")
_BARE = re.compile(r"[0-9]+")


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    s = text.strip().lower()
    if not s:
        raise ValueError(f"empty duration: {text!r}")
    if _BARE.fullmatch(s):
        return int(s)

    total = 0
    last_index = -1
    pos = 0
    while pos < len(s):
        m = _PART.match(s, pos)
        if m is None:
            raise ValueError(f"invalid duration: {text!r}")
        number, unit = m.groups()
        if unit not in _UNIT_SECONDS:
            raise ValueError(f"unknown unit {unit!r} in duration: {text!r}")
        index = _UNIT_ORDER.index(unit)
        if index == last_index:
            raise ValueError(f"unit {unit!r} used twice in duration: {text!r}")
        if index < last_index:
            raise ValueError(f"units out of order in duration: {text!r}")
        last_index = index
        total += int(number) * _UNIT_SECONDS[unit]
        pos = m.end()
    return total
