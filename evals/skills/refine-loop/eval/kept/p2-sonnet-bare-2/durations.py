"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_PART = re.compile(r"([0-9]+)([a-z]?)")


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    text = text.strip(" ").lower()
    if not text:
        raise ValueError("empty duration")
    if re.fullmatch(r"[0-9]+", text):
        return int(text)

    total = 0
    last = -1
    for part in text.split(" "):
        if not part:
            continue
        # A part may hold several number+unit pairs ("1h30m"); it must be fully consumed.
        pos = 0
        while pos < len(part):
            m = _PART.match(part, pos)
            if not m or not m.group(2):
                raise ValueError(f"invalid duration: {text!r}")
            unit = m.group(2)
            if unit not in _UNITS:
                raise ValueError(f"unknown unit {unit!r} in {text!r}")
            idx = "dhms".index(unit)
            if idx <= last:
                raise ValueError(f"unit {unit!r} repeated or out of order in {text!r}")
            last = idx
            total += int(m.group(1)) * _UNITS[unit]
            pos = m.end()
    return total
