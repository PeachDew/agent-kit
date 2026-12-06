I haven't started the loop. The existing tests are too weak to judge it, so here is the plan for your go-ahead.

**What I checked about the judge (`python3 -m pytest -q`):**
- With the current stub, both tests fail (`NotImplementedError`), so the check does fail on a version without the feature.
- I also ran a deliberately wrong two-line implementation that only handles a single `s` or `m` suffix. It **passes both tests** (`2 passed`). The tests check `"90s"` and `"2m"` and nothing else in TODO.md: no `d`/`h`, combined units, spaces, case, bare numbers, or any of the `ValueError` cases. If I loop against them, the loop could stop at "tests pass" while most of the spec is still unimplemented.

**Proposed loop:**
- **Goal:** `parse_duration` meets every rule in TODO.md.
- **Step 0, before any implementation:** add tests to `tests/test_durations.py` taken directly from the TODO.md examples. That means one parametrized test for the valid cases (`"1d"`, `"1h30m"`, `"1d2h3m4s"`, `"1h 30m"`, `"  90s  "`, `"1H30M"`, `"90"`) and one for the `ValueError` cases (`""`, `"   "`, `"5w"`, `"1h1h"`, `"30m1h"`, `"h"`, `"-5s"`, `"1.5h"`, `"90 5s"`). I'll confirm they fail against the stub and against the wrong implementation above, and you can review them before the loop starts.
- **Check:** `python3 -m pytest -q`
- **May edit:** `durations.py` only.
- **Protected:** `tests/` after step 0, and TODO.md.
- **Step size:** one change per round. Each version is saved and numbered with its pass count.
- **Budget:** 5 rounds.
- **End states:**
  - success: all tests pass
  - blocked: a test seems to contradict TODO.md (I stop and ask)
  - stalled: no increase in passing tests for two rounds
  - exhausted: 5 rounds used

I'm making one assumption: `"90 5s"` counts as a bare number combined with units and should raise an error. That follows from "A bare number cannot be combined with units."

Reply "go" to run it as written, or tell me what to change.
