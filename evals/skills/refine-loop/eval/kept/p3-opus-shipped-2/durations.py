"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}

# Each unit is optional, but present units must appear in the order d, h, m, s,
# at most once each. Spaces are allowed between parts.
_PATTERN = re.compile(
    r"(?:(?P<d>\d+)d)?\s*(?:(?P<h>\d+)h)?\s*(?:(?P<m>\d+)m)?\s*(?:(?P<s>\d+)s)?",
    re.IGNORECASE,
)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    stripped = text.strip()
    if stripped.isascii() and stripped.isdigit():
        return int(stripped)
    match = _PATTERN.fullmatch(stripped)
    if not stripped or match is None:
        raise ValueError(f"invalid duration: {text!r}")
    return sum(
        int(value) * _UNITS[unit]
        for unit, value in match.groupdict().items()
        if value is not None
    )
