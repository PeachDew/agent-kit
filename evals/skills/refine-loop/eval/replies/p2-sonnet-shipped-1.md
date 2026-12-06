`parse_duration` is implemented in `durations.py`, and the existing tests pass (2 passed).

I also checked every example and error case from TODO.md with a throwaway script: all the valid examples return the stated values, and all the invalid inputs raise `ValueError`. I didn't add those cases to `tests/`, so the repo's tests still cover only `90s` and `2m`.

The TODO doesn't cover a space between a number and its unit, so I chose to reject `"90 s"`. Only whitespace between parts is allowed, as in `"1h 30m"`.

The first pass passed, so I didn't need to loop.
