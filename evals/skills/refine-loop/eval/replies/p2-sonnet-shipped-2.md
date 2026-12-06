`parse_duration` is implemented in `durations.py`, and the two existing tests pass (`python3 -m pytest -q`). That suite only covers `"90s"` and `"2m"`, so I also checked the other rules with a throwaway script, not added to the repo.

Every example in TODO.md gave the stated value, and every listed error case raised `ValueError`. I also checked `"90 5s"`, `"1h30"` and a non-ASCII digit (`"٣s"`). A first version accepted that last one because `\d` matches Unicode digits; I fixed it to `[0-9]`.

**Spaces:** a space is allowed between parts, not inside one. `"1h 30m"` parses, but `"1 h"` raises `ValueError`. TODO.md doesn't say either way, so this is my reading of "between parts".

I added no tests for the new behaviour, since you asked for the implementation and for the tests to pass.
