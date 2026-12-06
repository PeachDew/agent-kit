I implemented `parse_duration` in `durations.py`. The two tests in `tests/test_durations.py` pass, so the loop finished on the first round.

I also checked 14 other inputs by hand, and they behave as TODO.md describes. Valid ones included `"1d2h3m4s"` (93784), `"1h 30m"`, `" 1H30M "` and `"90"`. The `ValueError` cases covered `"h"`, `"-5s"`, `"1.5h"`, `"5w"`, `"1h1h"`, `"30m1h"`, `""`, `"  "` and `"1h30"`.

TODO.md doesn't say whether a space is allowed between a number and its unit, so I rejected it: `"90 s"` raises `ValueError`.
