The loop ended in **success** after round 1. `python3 -m pytest -q` gives 18 passed, 0 failed.

**Check.** The original 2 tests covered only 2 of the rules, so I extended `tests/test_durations.py` to 18 tests, one per rule. Before building I ran it against the `NotImplementedError` stub (18 failures) and a naive regex version that ignores order and duplicates (11 failures). That showed it can fail. I did not edit the tests after that.

**Scores**

| Version | Result |
|---|---|
| stub | 18 failed |
| naive | 11 failed, 7 passed |
| v1 (`versions/durations_v1.py`) | 18 passed |

**Choices I made where TODO.md doesn't say**
- A space between a number and its unit (`"1 h"`) is rejected. TODO.md only allows spaces between parts.
- Only ASCII digits count as digits.
- `"90 5s"` and `"5s90"` raise `ValueError`.
- `"0"` returns 0.

None of these is checked against the real config files. Tell me if any should be different.

`LOOP.md` and `versions/` are untracked, and I haven't committed anything.
