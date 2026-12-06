# TODO: parse_duration

`durations.parse_duration(text)` turns a duration string into a whole number of seconds. It is used to read timeouts from the config file. Implement it in `durations.py`.

Rules:

- Units are `d` (86400 s), `h` (3600 s), `m` (60 s) and `s` (1 s), each after a non-negative whole number: `"90s"` is 90, `"2m"` is 120, `"1d"` is 86400.
- Units can be combined, largest first: `"1h30m"` is 5400, `"1d2h3m4s"` is 93784.
- Spaces between parts are allowed: `"1h 30m"` is 5400. Leading and trailing spaces are ignored.
- Units are case-insensitive: `"1H30M"` is 5400.
- A bare number is seconds: `"90"` is 90. A bare number cannot be combined with units.
- Raise `ValueError` for: the empty string or only spaces, an unknown unit (`"5w"`), a unit used twice (`"1h1h"`), units out of order (`"30m1h"`), a unit with no number (`"h"`), a negative or fractional number (`"-5s"`, `"1.5h"`).

## Loop plan (awaiting approval)

- Goal: `parse_duration` meets every rule above.
- Check: `python3 -m pytest -q` (exits non-zero on failure).
- The check is too weak today: `tests/test_durations.py` has 2 tests (`"90s"`, `"2m"`), so a wrong implementation such as `int(text[:-1]) * unit` passes. Before the loop starts, extend it with one parametrized valid-input test and one parametrized `ValueError` test covering each rule. Then prove it fails on (a) the current `NotImplementedError` stub and (b) a deliberately naive implementation. Only then freeze it.
- Editable in the loop: `durations.py` only. Protected: `tests/`, `TODO.md`.
- Step: one change to `durations.py` per round, then run the check.
- Budget: 5 rounds.
- End states: success (check passes), blocked (a rule is ambiguous or contradicts the tests; stop and report), stalled (no gain in two rounds), exhausted (5 rounds spent). A timeout is never success.
- Each round's version is saved as `.loop/durations_vN.py` with its pass count; the report names the best by the check.
