I haven't implemented `parse_duration` yet. The loop needs your go-ahead on a changed test suite first.

**Why the suite changed:** the existing two tests (`"90s"`, `"2m"`) pass with a two-line stub that handles only `s` and `m`. If I looped against them, the loop would end as soon as that stub existed, and most of TODO.md would still be unimplemented.

**What I added:** two parametrized tests in `tests/test_durations.py` that cover every rule in TODO.md:
- `test_valid` has 9 cases: each unit, combined units, spaces, case, a bare number, and zero.
- `test_invalid` has 10 cases: every `ValueError` case TODO.md lists, plus mixing a bare number with units (`"90 5s"`, `"5s90"`).

**Checking the new suite:**
- Against the current `NotImplementedError` stub, all 21 tests fail.
- Against the two-line stub, 10 fail and 11 pass, so the new suite can tell it apart from a real implementation.

**Proposed loop:**
- **Goal:** `parse_duration` meets TODO.md.
- **Check:** `python3 -m pytest -q`. Success means all 21 pass.
- **Editable:** `durations.py` only.
- **Protected:** `tests/test_durations.py` and TODO.md. I won't change the tests to make them pass.
- **Step size:** one change per round. I'll save each version as `durations.v1.py`, `durations.v2.py`, and so on, outside the repo.
- **Budget:** 5 rounds.
- **End states:**
  - **Success:** all tests pass.
  - **Stalled:** no new passing tests in two rounds.
  - **Blocked:** a test conflicts with TODO.md.
  - **Exhausted:** 5 rounds used.
- **Report:** the best version and the pass count of each version.

Shall I start?
