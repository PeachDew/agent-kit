"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_ORDER = "dhms"
_PART = re.compile(r"([0-9]+)([dhms])", re.IGNORECASE)
_WHOLE = re.compile(r"[0-9]+[dhms](?: *[0-9]+[dhms])*", re.IGNORECASE)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    stripped = text.strip(" ")
    if re.fullmatch(r"[0-9]+", stripped):
        return int(stripped)
    if not _WHOLE.fullmatch(stripped):
        raise ValueError(f"invalid duration: {text!r}")
    total = 0
    last = -1
    for number, unit in _PART.findall(stripped):
        unit = unit.lower()
        position = _ORDER.index(unit)
        if position <= last:
            raise ValueError(f"unit repeated or out of order in duration: {text!r}")
        last = position
        total += int(number) * _UNITS[unit]
    return total
