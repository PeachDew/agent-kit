The loop reached **success in round 1**: v1 passes 18 of 18 tests (`18 passed in 0.01s`).

| Version | Tests passing |
|---|---|
| stub (before the loop) | 0 / 18 |
| v1 (`/tmp/pd_versions/v1.py`, now in `durations.py`) | 18 / 18 |

**Changes:**
- **`tests/test_durations.py`:** I added the two parametrized tests from the plan. One checks 7 valid inputs and the other checks 9 inputs that must raise `ValueError`, all taken from TODO.md. Before implementing, I confirmed they fail against the stub (18 of 18) and against the deliberately wrong implementation (9 of 18).
- **`durations.py`:** a bare number is read as seconds. Anything else must fully match one regex that allows `d`, `h`, `m`, `s` in that order, each at most once, with optional spaces between parts and in any letter case. Any other input raises `ValueError`.

**Limits:**
- The tests cover only the TODO.md examples plus `"90 5s"`. Inputs outside those, such as `"1h  30m"` (several spaces) or leading zeros like `"01m"`, are accepted by the regex, but no test checks them.
- Nothing is committed.
