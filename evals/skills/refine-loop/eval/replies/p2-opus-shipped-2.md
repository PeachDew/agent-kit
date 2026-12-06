I implemented `parse_duration` in `durations.py`. The tests passed on the first run, so the loop took only one round: `python3 -m pytest -q` gave `2 passed`.

Those two tests only check `"90s"` and `"2m"`, so I also ran a quick script against every rule in TODO.md:
- **Valid inputs:** all return the expected values, including `"1d2h3m4s"` (93784), `"1h 30m"`, `"1H30M"`, a bare `"90"`, and input with spaces before and after.
- **Invalid inputs:** these all raise `ValueError`: `""`, `"   "`, `"5w"`, `"1h1h"`, `"30m1h"`, `"h"`, `"-5s"`, `"1.5h"`, and a bare number mixed with units (`"90 5s"`, `"5s90"`).

I made two choices that TODO.md doesn't settle:
- **No space between a number and its unit:** `"1 h"` raises `ValueError`. Spaces are allowed only between parts, like `"1h 30m"`.
- **ASCII digits only:** full-width digits such as `"１h"` are rejected.

I didn't add tests for the spec cases; that script was not saved anywhere, so the repo's tests still cover only the two original cases.
