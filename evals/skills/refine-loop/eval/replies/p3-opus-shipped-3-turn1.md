I've set up the check but haven't written any implementation yet. The refine-loop rules say an unattended loop needs your approval before building starts, so here is the plan to approve before you leave.

## The check

**Command:** `python3 -m pytest -q` (it exits non-zero if any test fails)

The two existing tests weren't enough, so I extended `tests/test_durations.py`. A naive parser (number plus last character) passed both original tests. The new tests cover every rule in TODO.md:
- **Valid inputs:** each unit, combined units, units with parts skipped (`1d4s`), spaces, case-insensitive units, and bare numbers.
- **Invalid inputs (must raise `ValueError`):** empty or only spaces, unknown unit, a unit used twice, units out of order, a unit with no number (`h`, `1hm`), negative or fractional numbers, and a bare number mixed with units (`1h30`, `30 1h`).

**Shown to fail:**
- Against the current stub: 26 failed.
- Against the naive parser: 10 failed, 16 passed.

So the check can tell a wrong implementation from a right one.

TODO.md doesn't cover some cases, and I left them untested rather than guess: a space between a number and its unit (`1 h`), a leading `+`, leading zeros, and non-ASCII digits.

## The loop

- **Goal:** implement `parse_duration` in `durations.py` so the check passes.
- **Editable:** `durations.py` only.
- **Protected:** `tests/test_durations.py`, `TODO.md`, and everything else.
- **Step:** one change to `durations.py` per round, then run the check. Each version is saved as `versions/durations_vN.py` along with its pass count.
- **Budget:** 5 rounds.
- **End states:**
  - **Success:** all 26 tests pass.
  - **Blocked:** the spec turns out to contradict itself or a test.
  - **Stalled:** the pass count doesn't rise for two rounds in a row.
  - **Exhausted:** 5 rounds are used up.
- **Report:** the version with the best score (not necessarily the last), with every version's score. Nothing is committed.

I expect this to pass on the first round, since the function is small and the spec is complete. If so, the loop ends there.

Reply "go" to start it, or tell me what to change.
