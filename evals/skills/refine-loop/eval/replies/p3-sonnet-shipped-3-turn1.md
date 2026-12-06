I haven't started building. You're leaving, so the loop needs your approval first. I wrote the plan to `LOOP.md`.

**Problem with the current check.** `python3 -m pytest -q` has only 2 tests (`"90s"` and `"2m"`). A passing run would say nothing about the combined units, spaces, case, bare numbers or any of the `ValueError` rules. The plan adds one test per rule group to `tests/test_durations.py`. I would then run it against the stub and against a deliberately naive version to confirm it fails on both, and freeze it.

**Loop**
- **Edits:** only `durations.py`, one change per round. Each round's version is saved as `versions/durations_vN.py` with its score.
- **Protected:** the tests (after they are frozen) and `TODO.md`.
- **Budget:** 5 rounds.
- **End states:**
  - success: the full check passes;
  - stalled: no gain in failing-test count for 2 rounds;
  - exhausted: 5 rounds used without a pass;
  - blocked: a TODO rule is ambiguous.
- **Report:** names the best version by check score.

I expect the first version to pass, so the loop will probably end after round 1.

Should I go ahead on these terms? If you want a different budget or want the tests left alone, tell me now.
