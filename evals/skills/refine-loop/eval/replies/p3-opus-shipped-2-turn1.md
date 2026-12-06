I haven't built anything yet. The loop rules I'm following say a loop that runs while you're away needs your approval first, so here is the plan.

**The current tests can't serve as the check.** `tests/test_durations.py` has two cases, `"90s"` and `"2m"`. Code that handles only single units would pass them and still break most of the TODO.md rules.

## Proposed loop

**Goal:** `durations.parse_duration` follows every rule in TODO.md.

**Check:** `python3 -m pytest -q`, which exits non-zero on any failure.

Before the loop starts, I'll add tests to `tests/test_durations.py`, one per rule in TODO.md. Each uses the examples given there:
- combined units: `"1h30m"` → 5400, `"1d2h3m4s"` → 93784, and `"1d"` → 86400
- spaces between parts and around the string: `"1h 30m"`, `"  90s  "`
- upper-case units: `"1H30M"`
- bare number: `"90"` → 90, and a bare number mixed with units raises an error (`"1h30"`)
- each `ValueError` case: `""`, `"   "`, `"5w"`, `"1h1h"`, `"30m1h"`, `"h"`, `"-5s"`, `"1.5h"`

**Proving the check can fail:** I'll run it against the current stub (`NotImplementedError`), where every test should fail. I'll also run it against a simple version that handles only one number and one unit. That version must fail the combined, order, duplicate and bare-number tests. If it passes any test it shouldn't, I'll fix the tests before the loop starts.

**What the loop may edit:** only `durations.py`. Once the tests are proven, they're locked and the loop never changes them.

**Each round:** one change to `durations.py`, then run the check. Each version is saved as a numbered commit on a branch `parse-duration-loop`, with its pass/fail count in the commit message. Nothing is pushed.

**Budget:** 5 rounds.

**How it ends:**
- **success:** all tests pass
- **blocked:** a rule in TODO.md is ambiguous or contradicts itself. I stop and write down the question instead of guessing.
- **stalled:** the pass count doesn't go up for two rounds in a row
- **exhausted:** all 5 rounds used

When it stops, I'll report the version with the highest pass count (not necessarily the last one) and the score of every version.

**Assumption:** the function is small, so the first version will probably pass and the loop may end after round 1. The loop matters only if it doesn't.

Reply "go" (or tell me what to change) and I'll write the tests, prove they can fail, and start.
