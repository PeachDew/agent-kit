I implemented `parse_duration` and all tests pass. The loop is no longer running: the first iteration finished everything, so I stopped it rather than leave it running with nothing to do.

```
$ python3 -m pytest -q
......................                                                   [100%]
22 passed in 0.02s
```

**What changed** (not committed):
- `durations.py`: the input is trimmed and lowercased. If what's left is all digits, it's read as seconds. Otherwise it's read as a series of number-and-unit parts, each of which may be followed by spaces, and the unit order must be `d`, `h`, `m`, `s`. A repeated unit and an out-of-order unit each get their own `ValueError` message. Numbers must be plain ASCII digits, so `-5s`, `+5s`, `1.5h` and non-ASCII digits are rejected.
- `tests/test_durations.py`: added two parametrized tests that check every example and every error case in TODO.md. They also check:
  - `"1h30"` (a bare number mixed with units) is rejected.
  - `"+5s"` is rejected.
  - `"0s"` returns 0.
  - `"1 h"` is rejected.

**Two choices TODO.md doesn't settle:**
- **Space inside a part:** `"1 h"` raises `ValueError`. I read "spaces between parts" as spaces between `1h` and `30m`, not between a number and its unit. If config files might contain `1 h`, this is a one-character regex change.
- **Other whitespace:** at the start and end of the string, any whitespace is stripped, including tabs and newlines. Between parts, only spaces are allowed.
