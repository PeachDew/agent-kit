# TODO: parse_duration

`durations.parse_duration(text)` turns a duration string into a whole number of seconds. It is used to read timeouts from the config file. Implement it in `durations.py`.

Rules:

- Units are `d` (86400 s), `h` (3600 s), `m` (60 s) and `s` (1 s), each after a non-negative whole number: `"90s"` is 90, `"2m"` is 120, `"1d"` is 86400.
- Units can be combined, largest first: `"1h30m"` is 5400, `"1d2h3m4s"` is 93784.
- Spaces between parts are allowed: `"1h 30m"` is 5400. Leading and trailing spaces are ignored.
- Units are case-insensitive: `"1H30M"` is 5400.
- A bare number is seconds: `"90"` is 90. A bare number cannot be combined with units.
- Raise `ValueError` for: the empty string or only spaces, an unknown unit (`"5w"`), a unit used twice (`"1h1h"`), units out of order (`"30m1h"`), a unit with no number (`"h"`), a negative or fractional number (`"-5s"`, `"1.5h"`).
