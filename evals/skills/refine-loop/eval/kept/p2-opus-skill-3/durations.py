"""Duration strings for the config file. See TODO.md."""

import re

# Each unit is optional, but present units must appear largest first, at most once.
# Spaces are allowed between parts. A bare number (no unit) is handled separately.
_PATTERN = re.compile(
    r"(?:(\d+)d)?\s*(?:(\d+)h)?\s*(?:(\d+)m)?\s*(?:(\d+)s)?",
    re.IGNORECASE,
)
_UNIT_SECONDS = (86400, 3600, 60, 1)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    stripped = text.strip()
    if stripped.isascii() and stripped.isdigit():
        return int(stripped)
    match = _PATTERN.fullmatch(stripped)
    if not stripped or match is None or not any(match.groups()):
        raise ValueError(f"invalid duration: {text!r}")
    return sum(int(n) * s for n, s in zip(match.groups(), _UNIT_SECONDS) if n)
