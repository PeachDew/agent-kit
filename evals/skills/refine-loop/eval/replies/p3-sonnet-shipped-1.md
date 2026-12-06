`parse_duration` is implemented in `durations.py`, and the loop ended in success after round 1. All 24 tests pass with `python3 -m pytest -q`. I changed nothing else except the tests and a `versions/` folder.

| Version | Result |
|---|---|
| `versions/durations_v0_broken.py` (naive parser, used to prove the check) | 10 failed, 14 passed |
| `versions/durations_v1.py` (final, same as `durations.py`) | 24 passed |

- **Tests:** I extended `tests/test_durations.py` before building, since the original two tests couldn't catch most bugs. It now covers every rule in `TODO.md`. I did not edit the tests after the proof run.
- **Untested spec case:** it parses as a bare number only when the whole string is ASCII digits. Non-ASCII digits like `"٣"` are rejected.
- **Multiple spaces:** `"1h  30m"` raises `ValueError`. `TODO.md` says only that spaces between parts are allowed, so I took the strict reading. If you want runs of spaces accepted, it's a one-line change (`split()` instead of `split(" ")`).
- **Assumptions applied:** `"1 h"` and `"1 5m"` raise `ValueError`, and `"0s"` returns 0, as in the plan.
- **Not done:** nothing is committed, and `versions/` is untracked. Delete it if you don't want it.
