The loop finished in round 1: the first version passes all 26 tests (`26 passed in 0.02s`).

| Version | Tests passed |
|---|---|
| `versions/durations_v1.py` (now also in `durations.py`) | 26 / 26 |

`parse_duration` in `durations.py` trims and lowercases the input. A bare number is returned as seconds; otherwise it reads number-and-unit pairs one at a time. Units must come in the order d, h, m, s, which rejects both a repeated unit and units out of order. Anything it can't parse raises `ValueError`.

TODO.md doesn't cover the following inputs, so no test checks them. I ran them by hand to see what the code does now:
- **Space between a number and its unit:** `"1 h"` raises `ValueError`.
- **Leading plus sign:** `"+5s"` raises `ValueError`.
- **Leading zeros:** `"01h"` returns 3600.
- **Several spaces between parts:** `"1h  30m"` returns 5400.
- **Tab between parts:** `"1\t30m"` raises `ValueError`. Only spaces are accepted between parts, though `strip()` removes tabs at the ends.

Nothing is committed. The working tree has the changed `durations.py`, the extended `tests/test_durations.py`, and an untracked `versions/` folder holding the saved round. You may want to delete `versions/` or add it to `.gitignore`.
