I implemented `parse_duration` in `durations.py`. Both tests in `tests/test_durations.py` passed on the first run (`2 passed in 0.01s`), so no further rounds were needed.

Those two tests only cover `"90s"` and `"2m"`, so passing them proves little. I also ran an ad-hoc script with every example in TODO.md:

- **Valid inputs give the right totals:** `1d`, `1h30m`, `1d2h3m4s`, `1h 30m`, leading and trailing spaces, `1H30M`, and a bare `90`.
- **Invalid inputs raise `ValueError`:** the empty string, only spaces, `5w`, `1h1h`, `30m1h`, `h`, `-5s`, `1.5h`, a bare number after units (`1h30`), and `1h,30m`.

I didn't add these to the test file, since you asked only for the implementation. Say if you want them added.

TODO.md doesn't cover two cases, so I chose:
- `"1 h"`, with a space between the number and its unit, raises `ValueError`. The spec only allows spaces between parts.
- Only ASCII digits count as numbers, so Unicode digits like `"١٢"` are rejected.
