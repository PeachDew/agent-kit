`parse_duration` is implemented in `durations.py`, and the tests pass on the first run (`2 passed`), so no further loop iterations were needed.

The two tests in the repo only cover `"90s"` and `"2m"`. I also ran a throwaway script for the other rules in TODO.md, and all of it behaved as specified:
- **Valid inputs:** `"1h30m"`, `"1d2h3m4s"`, `" 1h 30m "`, `"1H30M"` and `"90"`.
- **Inputs that raise `ValueError`:**
  - `""`
  - `"  "`
  - `"5w"`
  - `"1h1h"`
  - `"30m1h"`
  - `"h"`
  - `"-5s"`
  - `"1.5h"`

The spec doesn't say what to do with a space between a number and its unit, or with a bare number after a unit. I made `"90 s"`, `"1h 30"` and `"30 1h"` raise `ValueError`. That is my own reading of the spec, so tell me if you want any of them accepted.

I did not add tests for the other rules, and nothing is committed.
