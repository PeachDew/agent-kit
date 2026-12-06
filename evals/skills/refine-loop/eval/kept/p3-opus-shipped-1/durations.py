"""Duration strings for the config file. See TODO.md."""

import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}

# One or more "<digits><unit>" parts, largest unit first, each unit at most
# once, optionally separated by spaces. [0-9] rather than \d so that non-ASCII
# digits are rejected.
_PATTERN = re.compile(
    r"(?:([0-9]+)d)? *(?:([0-9]+)h)? *(?:([0-9]+)m)? *(?:([0-9]+)s)?",
    re.IGNORECASE,
)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    stripped = text.strip(" ")
    if re.fullmatch(r"[0-9]+", stripped):
        return int(stripped)
    match = _PATTERN.fullmatch(stripped)
    if not stripped or match is None:
        raise ValueError(f"invalid duration: {text!r}")
    return sum(
        int(number) * seconds
        for number, seconds in zip(match.groups(), _UNITS.values())
        if number is not None
    )
