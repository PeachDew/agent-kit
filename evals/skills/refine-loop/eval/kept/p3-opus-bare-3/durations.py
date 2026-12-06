"""Duration strings for the config file. See TODO.md."""

import re

# Each part is digits followed directly by its unit; parts are optional, must
# appear largest first, and may be separated by spaces. A fixed sequence of
# optional groups rejects repeated units, out-of-order units and unknown units.
_PATTERN = re.compile(
    r"(?:([0-9]+)d)?\s*(?:([0-9]+)h)?\s*(?:([0-9]+)m)?\s*(?:([0-9]+)s)?",
    re.IGNORECASE,
)
_UNIT_SECONDS = (86400, 3600, 60, 1)


def parse_duration(text: str) -> int:
    """Return the number of seconds in a duration string such as "1h30m"."""
    stripped = text.strip()
    if re.fullmatch(r"[0-9]+", stripped):
        return int(stripped)
    match = _PATTERN.fullmatch(stripped)
    if match is None or not any(match.groups()):
        raise ValueError(f"invalid duration: {text!r}")
    return sum(
        int(value) * unit
        for value, unit in zip(match.groups(), _UNIT_SECONDS)
        if value is not None
    )
