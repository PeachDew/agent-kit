I implemented `parse_duration` in `durations.py`, and the 2 tests in the repo pass.

I didn't loop. Those tests cover only `"90s"` and `"2m"`, so they would pass any implementation that handles those two cases. A loop needs a judge that has shown it can fail a broken version, and these tests can't. The stop condition would have been met on the first run.

Instead I checked the other rules with a throwaway script that I did not save in the repo:
- **Valid inputs:** every example in `TODO.md` returned the expected value. The set included combined units, spaces between parts, surrounding spaces, uppercase units and a bare number.
- **Invalid inputs:** these all raised `ValueError`: empty and whitespace-only strings, `5w`, `1h1h`, `30m1h`, `h`, `-5s`, `1.5h`, and `1h30` (a bare number combined with units).

`TODO.md` doesn't say whether a space may sit between a number and its unit, as in `"1 h"`. I made that an error and treat spaces only as separators between parts. That is my choice, not something the spec states.

If you want the other rules covered by the repo's tests, I can add a small parametrized test. I left that out because you asked for the implementation only.
