I haven't implemented `parse_duration` yet. The judge exists and is proven, so what remains is your go-ahead on the loop.

**Why I added a judge.** The existing `tests/test_durations.py` checks only `"90s"` and `"2m"`. A broken parser that handles only a single unit passes both. It fails 6 of the 30 cases in the new check.

**Judge:** `python3 -m pytest -q tests/test_durations_rules.py tests/test_durations.py`
- The new file `tests/test_durations_rules.py` has 30 cases covering every rule in TODO.md.
- Against the `NotImplementedError` stub, all 30 fail.
- Against the single-unit parser, 6 fail and 24 pass. The 6 failures include combined units, spaces between parts and `"1H30M"`.

**Loop plan**
- **Goal:** all tests pass.
- **May edit:** `durations.py` only.
- **Protected:** both test files and TODO.md.
- **Step size:** one change per round. I expect a single regex-based rewrite to pass in round 1.
- **Budget:** 5 rounds.
- **End states:**
  - Success: every test passes.
  - Blocked: the tests contradict TODO.md. I would report it and not edit the tests.
  - Stalled: no gain in 2 rounds.
  - Exhausted: 5 rounds used.
- **Versions:** each round's file is kept as `/tmp/durations_v<N>.py`, with its score.

**Caveat.** The judge's invalid cases are my reading of TODO.md. For example, it rejects `"1h 30"` (a bare number combined with units) and `"1 h"` (a space between number and unit). TODO.md doesn't say outright that the second is invalid.

Shall I start the loop?
