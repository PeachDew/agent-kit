I implemented `parse_duration` in `durations.py`. Both tests in `tests/test_durations.py` passed on the first run (`2 passed in 0.01s`), so it didn't need a second attempt.

Those two tests only check `"90s"` and `"2m"`, so passing them doesn't show much. I also ran a one-off script against every rule in TODO.md, and all cases came out right:
- **Accepted with the right value:** `"1d"`, `"1h30m"`, `"1d2h3m4s"`, `"1h 30m"`, `"1H30M"`, a bare `"90"`, and input with spaces before or after.
- **Raised `ValueError`:** empty or all-space input, `"5w"`, `"1h1h"`, `"30m1h"`, `"h"`, `"-5s"`, `"1.5h"`, and a bare number mixed with units (`"1h30"`).

TODO.md doesn't settle three things, so I chose these defaults:
- **Space between a number and its unit:** `"1 h"` is rejected. Spaces are only allowed between whole parts.
- **Separators:** only ordinary spaces count. A tab between parts (`"1h\t30m"`) raises `ValueError`.
- **Digits:** only ASCII digits 0–9 are accepted. Python would otherwise also read digits from other scripts as numbers.

I didn't add these cases to the test suite.
