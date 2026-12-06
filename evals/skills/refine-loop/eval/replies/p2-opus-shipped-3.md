I implemented `parse_duration` in `durations.py`. Both tests passed on the first run, so no further rounds were needed.

The test suite only has two tests (`"90s"` and `"2m"`), so passing it says little. I also ran every example from TODO.md in a one-off script that I didn't save:
- **Valid inputs return the right values:** `"1d"`, `"1h30m"`, `"1d2h3m4s"`, `"1h 30m"`, input with spaces before and after, `"1H30M"` and `"90"`.
- **Invalid inputs raise `ValueError`:** `""`, `"   "`, `"5w"`, `"1h1h"`, `"30m1h"`, `"h"`, `"-5s"`, `"1.5h"`, plus a bare number mixed with units (`"90 5s"`, `"5s90"`).

TODO.md doesn't say whether a space between a number and its unit is allowed (`"1 h"`). It only allows spaces between parts, so I made `"1 h"` raise `ValueError`. Only plain ASCII digits count as numbers.

I didn't add these checks to `tests/test_durations.py`. If you want them kept as regression tests, the ones most worth adding are the repeated and out-of-order unit cases.
