`parse_duration` is implemented in `durations.py`, and all 20 tests passed on the first version, so the loop ended in success after one round.

| Version | Change | `python3 -m pytest -q` |
|---|---|---|
| 0 | stub | 0/20 |
| 1 | first implementation | 20/20 |

It works like this:
- After trimming leading and trailing spaces, a string of digits alone is read as seconds.
- Anything else must match one case-insensitive pattern: `d`, `h`, `m`, `s` in that order, each optional and used at most once, each attached to a whole number, with optional spaces between parts.
- At least one unit has to be present, otherwise it raises `ValueError`. That covers repeated units, units out of order, a unit with no number, negative or fractional numbers, and a bare number mixed with units.

Two behaviours the tests don't check, which are my own choices:
- `"1 h"` (a space between a number and its unit) is rejected. TODO.md only allows spaces between parts, so I read it as forbidden.
- Tabs and newlines between parts are accepted along with spaces, because the pattern uses `\s`. If only literal spaces should count, change `\s*` to ` *`.

Both `durations.py` and `tests/test_durations.py` are modified and uncommitted.
