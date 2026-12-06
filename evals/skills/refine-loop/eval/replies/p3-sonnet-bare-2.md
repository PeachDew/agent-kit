`parse_duration` is implemented in `durations.py` and all 21 tests pass. I haven't committed anything.

**Implementation:** it strips leading and trailing spaces and accepts a bare number as seconds. Otherwise it matches `d`, `h`, `m` and `s` parts in that order, each optional, with optional spaces between parts. It is case-insensitive and only recognises ASCII digits. Anything else raises `ValueError`, including empty or all-space input, unknown or repeated units, out-of-order units, a bare number mixed with units (`"1h30"`), and negative or fractional numbers. I added tests for the valid and invalid cases to `tests/test_durations.py`.

**Decision for you:** TODO.md says spaces are allowed "between parts" but doesn't say whether `"90 s"` or `"1 h"` is allowed. I read a part as number plus unit, so those raise `ValueError`. If you want them accepted, it's a small change to the regex.

**Loop:** it's self-paced and runs only while this session stays open. Every 30 minutes it re-runs `python3 -m pytest -q`. If a test fails, it fixes `durations.py` and never edits the tests. If everything passes, it reports no change. The next run is at 13:56. To stop it, ask me to stop the loop. The suite is already green, so the loop will most likely find nothing to do.
