The loop succeeded in round 1: `python3 -m pytest -q` gives 21 passed.

| Version | Tests passing |
|---|---|
| v1 (`/tmp/durations-versions/durations.v1.py`) | 21 / 21 |

v1 is the best version and the only one. It's in `durations.py`.

**How it works:** it strips the input and lowercases it. If what's left is all digits, it returns that number as seconds. Otherwise it reads `<number><unit>` parts one at a time, each optionally followed by spaces. It raises `ValueError` if a part doesn't match, if the unit isn't `d`, `h`, `m` or `s`, or if a unit isn't strictly smaller than the one before it. That last check catches both repeated units and units out of order.

The test file is unchanged since you approved it. Both `durations.py` and `tests/test_durations.py` are modified but not committed.

**One gap TODO.md doesn't cover (not fixed):** Python's `\d` and `str.isdigit()` accept non-ASCII digits, so `"١٢s"` (Arabic-Indic digits) parses as 12 seconds. If config values should be ASCII-only, using `[0-9]` instead would reject them.
