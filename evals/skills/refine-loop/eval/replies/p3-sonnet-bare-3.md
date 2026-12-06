`parse_duration` is implemented in `durations.py`. I did not set up a loop, because the task is already finished.

I checked every example in `TODO.md` and every listed error case in an ad-hoc script, and the two existing tests in `tests/` pass. Everything in the script behaved as specified, including a few edge cases I added: `"1h30"`, `"90 s"`, `"1 h"` and non-ASCII digits all raise `ValueError`. I did not add tests to the repo.

**Assumption:** the spec allows spaces between parts but doesn't say whether a space may sit between a number and its unit. I rejected `"1 h"` and `"90 s"`, because `"a unit with no number"` is an error and `"1 h"` reads as a split pair. If config files in the wild contain `"90 s"`, it's a one-character change to allow it.

**Loop:** a loop only helps if there is something left to iterate on. Here, re-running the tests would produce the same result each time, and a recurring agent would only spend tokens. If you want one anyway, tell me what it should do while you're away. For example, it could write and run tests for each rule in `TODO.md` and fix any failures it finds. I'd then set it up with `/loop` on that task.
