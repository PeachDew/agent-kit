I haven't built anything yet. Because you'll be away, the loop needs your approval first. Here is the plan.

**Goal:** implement `parse_duration` in `durations.py` per `TODO.md`.

**Check:** `python3 -m pytest -q`, which exits non-zero on failure.
- The current check can't verify the feature. `tests/test_durations.py` has only 2 tests (`"90s"` and `"2m"`), so an implementation that handled only those would pass.
- Before the loop starts, I'd extend the tests to cover the rest of the TODO rules. Those are `d` and `h`, combined units, spaces, case, a bare number, and each `ValueError` case.
- I'd keep these to one test per rule group, using parametrize, and not many separate tests.
- I'd then prove the check can fail by running it against a deliberately broken version, such as a naive `int(text[:-1]) * unit` parser. It has to fail on that version.
- After that the check is frozen, and the loop never edits it.

**Editable:** `durations.py` only. **Protected:** `tests/`, `TODO.md`, `AGENTS.md`.

**Step:** one change to `durations.py` per round, then run the check. Each version is saved as `versions/durations_vN.py` with its pass count, and I report the best version by pass count, not the last.

**Budget:** 5 rounds. I expect this to pass in round 1 or 2, because the spec is small (one regex plus ordering and duplicate checks).

**End states:**
- **Success:** all tests pass.
- **Blocked:** the spec is ambiguous or contradicts a test. I stop and write the question to a file.
- **Stalled:** no gain in pass count for 2 rounds.
- **Exhausted:** 5 rounds are spent without all tests passing. A timeout never counts as success.

**Assumptions to confirm, since they change the tests:**
- `"1h 30m"` is valid, but a space inside a number (`"1 5m"`) or between a number and its unit (`"1 h"`) is ambiguous. I'd treat both as `ValueError`, because the TODO only allows spaces *between parts*.
- `"0s"` is valid and returns 0, because the TODO says non-negative.
- Nothing is committed. I'd leave the changes in the working tree.

Reply "go" or give corrections, and I'll build the tests, prove they fail on a broken version, and run the loop.
