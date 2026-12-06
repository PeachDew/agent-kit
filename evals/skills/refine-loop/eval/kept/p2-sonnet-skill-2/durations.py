"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = (("d", 86400), ("h", 3600), ("m", 60), ("s", 1))
_PART = re.compile(r"(?:(\d+)d)?\s*(?:(\d+)h)?\s*(?:(\d+)m)?\s*(?:(\d+)s)?", re.ASCII)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    s = text.strip().lower()
    if not s:
        raise ValueError("empty duration")
    if re.fullmatch(r"\d+", s, re.ASCII):
        return int(s)
    m = _PART.fullmatch(s)
    if not m:
        raise ValueError(f"invalid duration: {text!r}")
    return sum(int(g) * mult for g, (_, mult) in zip(m.groups(), _UNITS) if g)
