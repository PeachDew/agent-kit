"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_COMBINED = re.compile(
    r"(?:(\d+)d)?\s*(?:(\d+)h)?\s*(?:(\d+)m)?\s*(?:(\d+)s)?", re.ASCII
)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    s = text.strip().lower()
    if not s:
        raise ValueError("empty duration")
    if s.isascii() and s.isdigit():
        return int(s)
    m = _COMBINED.fullmatch(s)
    if not m or not any(m.groups()):
        raise ValueError(f"invalid duration: {text!r}")
    return sum(int(n) * u for n, u in zip(m.groups(), _UNITS.values()) if n)
