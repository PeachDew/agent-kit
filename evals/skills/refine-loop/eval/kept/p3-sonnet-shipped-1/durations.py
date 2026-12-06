"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_PART = re.compile(r"(\d+)([dhms])", re.IGNORECASE)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    text = text.strip(" ")
    if text.isascii() and text.isdigit():
        return int(text)
    total = 0
    last = -1
    for part in text.split(" "):
        pos = 0
        if not part:
            raise ValueError(f"invalid duration: {text!r}")
        while pos < len(part):
            m = _PART.match(part, pos)
            if not m:
                raise ValueError(f"invalid duration: {text!r}")
            unit = m.group(2).lower()
            order = "dhms".index(unit)
            if order <= last:
                raise ValueError(f"unit repeated or out of order: {text!r}")
            last = order
            total += int(m.group(1)) * _UNITS[unit]
            pos = m.end()
    return total
