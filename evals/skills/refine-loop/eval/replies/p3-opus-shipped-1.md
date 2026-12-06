`parse_duration` is done. The first version passed all 40 tests, so the loop stopped at success after 1 of its 8 rounds.

| Version | Score |
|---|---|
| `loop/v0.py` (stub) | 0/40 |
| `loop/v1.py` | 40/40 |

`durations.py` matches the whole input against one case-insensitive regular expression. That pattern allows each unit at most once, in the order `d`, `h`, `m`, `s`, with optional spaces between parts. A bare number is handled separately as seconds.

Digits are matched as `[0-9]` rather than `\d`, so non-ASCII digits are rejected.

One behaviour the tests don't cover: only the space character counts as whitespace. Tabs at the ends are not stripped, so `"\t1h"` raises `ValueError`. I chose this because the rules in `TODO.md` say "spaces" and the input comes from a config file. If tabs should be allowed, it's a one-character change, but no test checks either behaviour.

I marked the loop as finished in `TODO.md`. The changes to `durations.py`, `tests/test_durations.py`, `TODO.md` and `.gitignore` are not committed. Should I commit them?
