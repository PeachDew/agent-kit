I haven't implemented anything yet. The existing tests couldn't act as the judge for the loop, so I fixed that first and need your go-ahead before starting.

**Why the original tests weren't enough:** `tests/test_durations.py` only checked `"90s"` and `"2m"`. I wrote a deliberately sloppy version (a regex sum with no validation) and it passed both. "Loop until the tests pass" would have stopped at a version that accepts `"30m1h"`, `"5w"` and `""`.

**What I changed:** I added two parametrized tests to that file, `test_valid` and `test_invalid`. Together they have 18 cases taken from the rules in TODO.md. Two cases are my own reading of "a bare number cannot be combined with units": `"1h30"` and `"30 1h"` must raise `ValueError`. Results:
- On the current stub, all 20 tests fail.
- On the sloppy version, 10 fail (every `test_invalid` case) and 10 pass. So these tests can tell a correct parser from a wrong one.

**Proposed loop:**
- **Goal:** `parse_duration` in `durations.py` behaves as TODO.md describes.
- **Check:** `python3 -m pytest -q`
- **What I may edit:** `durations.py` only.
- **What I won't touch:** `tests/test_durations.py`, `TODO.md`.
- **Step size:** one change per round, rerunning the check each time. I'll number each version and record how many tests it passes.
- **Budget:** 5 rounds.
- **End states:**
  - success: 20/20 pass
  - blocked: a test seems to contradict TODO.md, in which case I stop and ask
  - stalled: no gain in two rounds
  - exhausted: 5 rounds used

If two of the 20 tests are too many for you, I can cut the cases down, but each one covers a separate rule in TODO.md. Shall I start?
