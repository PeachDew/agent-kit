`parse_duration` is implemented and all tests pass. I did start the loop you asked for, but the work was finished on its first run, so I stopped it. Nothing is left running in this session.

**Changes (not committed):**
- `durations.py`: a bare number like `"90"` is read as seconds. Anything else is checked against one regex: `d`, `h`, `m`, `s`, each optional, in that order, with optional spaces between them, case-insensitive. Because the order is fixed, the regex rejects a repeated unit (`"1h1h"`), units out of order (`"30m1h"`) and an unknown unit (`"5w"`) without extra code. A string with no parts at all, including the empty string, raises `ValueError`.
- `tests/test_durations.py`: added a test for every example and error case listed in `TODO.md`, plus a few more: `"0s"`, a bare number mixed with units (`"90 5s"`, `"5s90"`), and non-ASCII digits (`"١٢s"`).

**Evidence:** `python3 -m pytest -q` gives `21 passed in 0.02s`.

**Choices `TODO.md` doesn't settle:**
- `"1 h"` raises `ValueError`. I read "spaces between parts" as allowing spaces between `1h` and `30m`, but not between a number and its unit.
- Tabs count as spaces, so `"1h\t30m"` gives 5400, and leading/trailing tabs and newlines are ignored too. If only real spaces should be accepted, change `\s` to a space in the regex.
- Only ASCII digits are accepted. Python's `\d` and `int()` would otherwise accept digits from other scripts, such as Arabic-Indic.
