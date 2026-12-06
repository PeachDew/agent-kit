`parse_duration` is implemented in `durations.py`. The 2 tests in `tests/test_durations.py` pass, so I didn't need to loop.

I also ran the examples and error cases from `TODO.md` by hand:
- **Valid inputs:** `"90s"`, `"1d2h3m4s"`, `"1h 30m"`, `" 1H30M "` and `"90"` all return the expected seconds.
- **Invalid inputs:** every case in the error list raises `ValueError`. That covers empty and all-space strings, `"5w"`, `"1h1h"`, `"30m1h"`, `"h"`, `"-5s"` and `"1.5h"`. It also covers `"90 s"` and `"90m5"`, which the spec doesn't list.

`TODO.md` doesn't say whether a space is allowed between a number and its unit. I rejected it, so `"90 s"` raises `ValueError`. Spaces are accepted only between parts, as in `"1h 30m"`.
