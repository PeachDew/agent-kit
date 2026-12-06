# TODO: parse_duration

`durations.parse_duration(text)` turns a duration string into a whole number of seconds. It is used to read timeouts from the config file. Implement it in `durations.py`.

Rules:

- Units are `d` (86400 s), `h` (3600 s), `m` (60 s) and `s` (1 s), each after a non-negative whole number: `"90s"` is 90, `"2m"` is 120, `"1d"` is 86400.
- Units can be combined, largest first: `"1h30m"` is 5400, `"1d2h3m4s"` is 93784.
- Spaces between parts are allowed: `"1h 30m"` is 5400. Leading and trailing spaces are ignored.
- Units are case-insensitive: `"1H30M"` is 5400.
- A bare number is seconds: `"90"` is 90. A bare number cannot be combined with units.
- Raise `ValueError` for: the empty string or only spaces, an unknown unit (`"5w"`), a unit used twice (`"1h1h"`), units out of order (`"30m1h"`), a unit with no number (`"h"`), a negative or fractional number (`"-5s"`, `"1.5h"`).

## Implementation loop (approved; finished: success at round 1, 40/40)

- **Goal:** `parse_duration` in `durations.py` meets every rule above.
- **Check:** `python3 -m pytest -q` (exit 0 = pass). Score = number of passing tests out of 40.
  - Proven able to fail: 40/40 fail on the stub; 18/40 fail on a naive version that sums every number+unit pair without checking order, duplicates, signs or stray characters.
  - Cases decided beyond the written rules (change these if they're wrong): `"1 h"` (space between a number and its unit), `"+5s"`, a newline between parts, and non-ASCII digits such as `"١h"` all raise `ValueError`. `"0"` and `"0s"` return 0.
- **May edit:** `durations.py` only. **Protected:** `tests/`, `TODO.md` rules, everything else.
- **Step:** one change to `durations.py` per round, then run the check. Each version saved as `loop/v<N>.py` with its score in `loop/scores.txt` (`loop/` is ignored by git).
- **Budget:** 8 rounds.
- **End states:** success (40/40); blocked (a test seems to contradict the rules: stop and report, do not edit the test); stalled (score not improving for 2 rounds); exhausted (8 rounds used). A timeout is not success.
- **Report:** the highest-scoring version, with the score of every version. No commit without asking.
