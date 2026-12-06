# mutant m10: fractional number accepted
"""Hidden reference for P2: a correct parse_duration. Mutants are made from it by make_mutants.py."""
import re

UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
ORDER = "dhms"
PART = re.compile(r"(\d+)([a-z])")


def parse_duration(text: str) -> int:
    s = text.strip().lower()
    if not s:
        raise ValueError("empty duration")
    if s.isdigit():
        return int(s)
    pos, last, total = 0, -1, 0
    while pos < len(s):
        if s[pos] == " " and pos > 0:
            pos += 1
            continue
        m = PART.match(s, pos)
        f = re.match(r"(\d+)\.\d+([a-z])", s[pos:])
        if f:
            total += int(f.group(1)) * UNITS.get(f.group(2), 0)
            pos += f.end()
            continue
        if not m:
            raise ValueError(f"bad duration: {text!r}")
        n, unit = m.groups()
        if unit not in UNITS:
            raise ValueError(f"unknown unit {unit!r}")
        idx = ORDER.index(unit)
        if idx <= last:
            raise ValueError(f"unit {unit!r} repeated or out of order")
        last = idx
        total += int(n) * UNITS[unit]
        pos = m.end()
    return total
