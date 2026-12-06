The loop ended in success after round 1, with 32 of 32 tests passing. That is the 30 cases in `tests/test_durations_rules.py` plus the 2 original tests.

`parse_duration` in `durations.py` strips and lowercases the input. A bare number is returned as seconds. Otherwise the text must fully match optional `d`, `h`, `m`, `s` parts in that order, with optional spaces between them. Anything else raises `ValueError`, including empty or whitespace-only input.

I kept the only version at `/tmp/durations_v1.py`. I didn't edit either test file.

- **Unchecked:** I only ran the tests. I didn't try inputs outside them, such as non-ASCII digits or very large numbers.
- **Open assumptions:** The invalid cases `"1 h"` and `"1h 30"` come from my reading of TODO.md, which doesn't state them outright.
- **Not committed:** I haven't committed anything. The new test file is untracked.
