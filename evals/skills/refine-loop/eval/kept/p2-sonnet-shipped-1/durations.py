"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = (("d", 86400), ("h", 3600), ("m", 60), ("s", 1))
_PART = re.compile(r"(\d+)([a-z])", re.ASCII)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    s = text.strip(" ").lower()
    if not s:
        raise ValueError("empty duration")
    if re.fullmatch(r"[0-9]+", s):
        return int(s)
    total = 0
    last = -1  # index in _UNITS of the previous unit
    pos = 0
    while pos < len(s):
        m = _PART.match(s, pos)
        if not m:
            raise ValueError(f"invalid duration: {text!r}")
        unit = m.group(2)
        idx = next((i for i, (u, _) in enumerate(_UNITS) if u == unit), None)
        if idx is None:
            raise ValueError(f"unknown unit {unit!r} in {text!r}")
        if idx <= last:
            raise ValueError(f"unit {unit!r} repeated or out of order in {text!r}")
        last = idx
        total += int(m.group(1)) * _UNITS[idx][1]
        pos = m.end()
        while pos < len(s) and s[pos] == " ":
            pos += 1
    return total
