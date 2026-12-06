"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_PART = re.compile(r"([0-9]+)([dhms])", re.IGNORECASE)
_FULL = re.compile(r"[0-9]+[dhms]( *[0-9]+[dhms])*", re.IGNORECASE)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    text = text.strip(" ")
    if re.fullmatch(r"[0-9]+", text):
        return int(text)
    if not _FULL.fullmatch(text):
        raise ValueError(f"invalid duration: {text!r}")
    total = 0
    last = -1
    for number, unit in _PART.findall(text):
        rank = "dhms".index(unit.lower())
        if rank <= last:
            raise ValueError(f"units repeated or out of order: {text!r}")
        last = rank
        total += int(number) * _UNITS[unit.lower()]
    return total
