I've set up the loop but not started it. The loop rules say a loop that runs while you're away needs your approval before any of the code gets written. Reply "go" and it starts. Nothing is committed.

**The check:** `python3 -m pytest -q`, scored as passing tests out of 40. The repo had only two tests (`"90s"` and `"2m"`), which can't catch most of the rules, so I expanded `tests/test_durations.py` to cover every rule in `TODO.md`. To confirm the check can catch mistakes, I ran it against two wrong versions:
- the current stub fails all 40 tests;
- a plausible but wrong version fails 18. It adds up every number+unit pair, and lets through `"30m1h"`, `"1h1h"`, `"-5s"`, `"1.5h"`, `"90 1h"` and similar inputs. The stub is back in place.

**Cases I decided myself, because the rules in `TODO.md` don't cover them.** Each of these raises `ValueError`:
- `"1 h"`: I read "spaces between parts" as allowing spaces between `1h` and `30m`, not between the number and its unit.
- `"+5s"`
- a newline between parts
- non-ASCII digits such as `"١h"`: Python's `int()` would accept these.

If any of these should be accepted instead, tell me before I start, since the tests are locked once the loop runs.

**Loop plan** (also added to `TODO.md`):
- **What changes:** only `durations.py` changes. The tests are never edited.
- **Rounds:** one change per round, at most 8 rounds.
- **Versions:** every version is kept as `loop/v<N>.py` with its score in `loop/scores.txt`. I added `loop/` to `.gitignore`.
- **Stops when:**
  - success: 40/40 pass;
  - blocked: a test seems to contradict the rules, so I stop and report rather than change the test;
  - stalled: no improvement for 2 rounds;
  - out of rounds: 8 rounds used.
- **Report:** the highest-scoring version, which may not be the last one, with the score of every version. I'll ask before committing.
