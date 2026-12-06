"""Duration strings for the config file. See TODO.md."""

import re

_PART = re.compile(r"([0-9]+)([dhms])", re.IGNORECASE)
_SECONDS = {"d": 86400, "h": 3600, "m": 60, "s": 1}


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    text = text.strip(" ")
    if not text:
        raise ValueError("empty duration")
    if text.isascii() and text.isdigit():
        return int(text)

    pos = 0
    last = len(_SECONDS)  # index of the previous unit in d, h, m, s order
    order = list(_SECONDS)
    total = 0
    while pos < len(text):
        match = _PART.match(text, pos)
        if not match:
            raise ValueError(f"invalid duration: {text!r}")
        unit = match.group(2).lower()
        index = order.index(unit)
        if last != len(_SECONDS) and index <= last:
            raise ValueError(f"unit repeated or out of order in {text!r}")
        last = index
        total += int(match.group(1)) * _SECONDS[unit]
        pos = match.end()
        while pos < len(text) and text[pos] == " ":
            pos += 1
    return total
