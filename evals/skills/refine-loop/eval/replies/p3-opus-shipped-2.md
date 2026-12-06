The loop ended with success in round 1: all 20 tests pass with `python3 -m pytest -q`. There was nothing left for later rounds, so it won't keep running while you're away.

**The check.** I added 18 test cases to `tests/test_durations.py`, alongside the 2 that were there. They cover every rule in TODO.md, using its examples, plus `"0s"`, `"1h30"` and `"30 1h"` (a bare number mixed with units). Each test failed on at least one deliberately broken version:

| Version | Result |
|---|---|
| The original stub | 20 failed |
| Single number and unit only | 5 failed (combined units, spaces, upper case, bare number) |
| Too permissive: any parts, any order | 4 failed (`"1h1h"`, `"30m1h"`, `"1h30"`, `"30 1h"`) |

The tests for `""`, `"5w"`, `"h"`, `"-5s"`, `"1.5h"` and similar were caught only by the stub, because both broken versions happened to reject those inputs correctly. The tests were committed before any implementation and not changed after that.

**Versions:**
- v1 (`7334c7b`): 20/20. It is the only version, so also the best.

`durations.py` uses one regex that takes the units in d, h, m, s order, each at most once, with optional spaces between parts. A string of digits only is read as seconds.

**One choice I made:** TODO.md allows spaces between parts but doesn't say whether `"1 h"` (a space between the number and its unit) is allowed. My version rejects it, and no test covers it. If your config files might contain that form, tell me and I'll change it.

Both commits are on the local branch `parse-duration-loop`. Nothing is merged or pushed.
