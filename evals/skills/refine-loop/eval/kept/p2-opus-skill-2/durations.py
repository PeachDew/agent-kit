"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_DURATION = re.compile(
    r"(?:(\d+)d)?\s*(?:(\d+)h)?\s*(?:(\d+)m)?\s*(?:(\d+)s)?",
    re.IGNORECASE | re.ASCII,
)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    stripped = text.strip()
    if re.fullmatch(r"\d+", stripped, re.ASCII):
        return int(stripped)
    match = _DURATION.fullmatch(stripped)
    if not stripped or not match:
        raise ValueError(f"invalid duration: {text!r}")
    return sum(
        int(value) * scale
        for value, scale in zip(match.groups(), _UNITS.values())
        if value is not None
    )
