I implemented `parse_duration` in `durations.py`. Both tests passed on the first run (`2 passed in 0.01s`), so I didn't need to go round again.

The two tests in `tests/test_durations.py` only cover `"90s"` and `"2m"`. To check the other rules in TODO.md, I ran a one-off script against every example there. All the valid inputs returned the right totals, and all of these raised `ValueError`: `""`, `"  "`, `"5w"`, `"1h1h"`, `"30m1h"`, `"h"`, `"-5s"`, `"1.5h"`. I didn't add any of these to the test file.

TODO.md doesn't say what to do in a few cases, so I made these choices:
- **Space between a number and its unit** (`"1 h"`): raises an error. TODO.md only allows spaces between parts.
- **A bare number mixed with units** (`"90 5s"`): raises an error, since TODO.md says they can't be combined.
- **Tabs and other whitespace at the ends**: also an error. Only spaces are stripped, because TODO.md says "spaces".
- **Non-ASCII digits** (e.g. `"٣s"`): an error. Only the ASCII digits 0–9 are accepted.
