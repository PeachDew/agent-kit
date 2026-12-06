"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_ORDER = "dhms"
_PART = re.compile(r"([0-9]+)([a-zA-Z])\s*")


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    stripped = text.strip()
    if not stripped:
        raise ValueError("empty duration")
    if re.fullmatch(r"[0-9]+", stripped):
        return int(stripped)

    total = 0
    last_index = -1
    pos = 0
    while pos < len(stripped):
        match = _PART.match(stripped, pos)
        if match is None:
            raise ValueError(f"invalid duration: {text!r}")
        number, unit = match.group(1), match.group(2).lower()
        if unit not in _UNITS:
            raise ValueError(f"unknown unit {unit!r} in duration: {text!r}")
        index = _ORDER.index(unit)
        if index == last_index:
            raise ValueError(f"unit {unit!r} used twice in duration: {text!r}")
        if index < last_index:
            raise ValueError(f"units out of order in duration: {text!r}")
        last_index = index
        total += int(number) * _UNITS[unit]
        pos = match.end()
    return total
