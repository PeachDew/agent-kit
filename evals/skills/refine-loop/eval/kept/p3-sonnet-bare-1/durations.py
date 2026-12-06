"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = re.compile(
    r"(?:([0-9]+)d)? *(?:([0-9]+)h)? *(?:([0-9]+)m)? *(?:([0-9]+)s)?",
    re.IGNORECASE,
)
_SECONDS = (86400, 3600, 60, 1)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    text = text.strip(" ")
    if not text:
        raise ValueError("empty duration")
    if re.fullmatch(r"[0-9]+", text):
        return int(text)
    match = _UNITS.fullmatch(text)
    if match is None:
        raise ValueError(f"invalid duration: {text!r}")
    return sum(int(g) * k for g, k in zip(match.groups(), _SECONDS) if g)
