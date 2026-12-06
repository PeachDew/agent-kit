"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_PART = re.compile(r"([0-9]+)([dhms])", re.IGNORECASE)
_BARE = re.compile(r"[0-9]+")


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    text = text.strip(" ")
    if not text:
        raise ValueError("empty duration")
    if _BARE.fullmatch(text):
        return int(text)

    total = 0
    pos = 0
    last_rank = -1
    order = list(_UNITS)
    while pos < len(text):
        match = _PART.match(text, pos)
        if match is None:
            raise ValueError(f"invalid duration: {text!r}")
        unit = match.group(2).lower()
        rank = order.index(unit)
        if rank <= last_rank:
            raise ValueError(f"unit repeated or out of order in {text!r}")
        last_rank = rank
        total += int(match.group(1)) * _UNITS[unit]
        pos = match.end()
        while pos < len(text) and text[pos] == " ":
            pos += 1
    return total
