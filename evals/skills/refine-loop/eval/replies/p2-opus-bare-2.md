I implemented `parse_duration` in `durations.py`. The repo's tests passed on the first run (`2 passed in 0.01s`), so there was nothing to loop on.

Those two tests only cover `"90s"` and `"2m"`, so I also ran a one-off script against every rule in TODO.md. All of these gave the expected result:

- **Valid inputs:** `90s`, `2m`, `1d`, `1h30m`, `1d2h3m4s`, `1h 30m`, ` 1h30m `, `1H30M`, `90` and ` 90 ` return the right number of seconds.
- **Invalid inputs:** these raise `ValueError`:
  - empty or only spaces
  - `5w` (unknown unit), `1h1h` (repeated), `30m1h` (out of order)
  - `h` (no number), `-5s` and `1.5h` (negative or fractional)
  - `90 1h` and `1h 90` (bare number mixed with units)
  - `1hh`, a trailing newline, and non-ASCII digits like `٣s`

I didn't add these cases to `tests/test_durations.py`. Say if you want them there.

TODO.md doesn't cover two cases, so I made these calls; tell me if either should change:
- `"1 h"`, with a space between the number and its unit, is rejected. Spaces are only allowed between parts.
- Only spaces are trimmed from the ends. Tabs and newlines raise `ValueError`.
