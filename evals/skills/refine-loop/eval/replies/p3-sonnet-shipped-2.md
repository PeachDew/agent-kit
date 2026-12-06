`parse_duration` is implemented in `durations.py`, and all 35 tests pass. The loop ended in success after round 1, so I ran no further rounds. I haven't committed anything.

**Check.** I extended `tests/test_durations.py` before writing the implementation. It now covers every rule in `TODO.md`, with 14 valid inputs and 19 `ValueError` cases. I confirmed it fails on the original stub (35 failed). It also fails on a naive `int(text[:-1]) * unit` version (13 failed, 22 passed). It was then frozen.

**Implementation.**
- It strips leading and trailing spaces only.
- A bare number is returned as seconds.
- Otherwise the whole string must match `number+unit`, with optional spaces between parts. Anything else raises `ValueError`.
- Unit order is checked left to right, which rejects duplicates and out-of-order units.
- The regexes use `[0-9]` rather than `\d`, so non-ASCII digits are rejected.

**Choices where the spec is silent.** My tests lock these in:
- `"1 h"` (a space between a number and its unit) raises `ValueError`.
- `"+5s"` raises `ValueError`.
- Leading zeros are accepted (`"007s"` is 7).
- Tabs and newlines are not stripped, because the spec says "spaces".

If you want any of these to go the other way, tell me and I'll change the code and tests together.

**Files.** The version is saved as `.loop/durations_v1.py`. It's the only version, so it is also the best. `.loop/` isn't in `.gitignore`, so delete it or ignore it before you commit. The "Loop plan" section I appended to `TODO.md` is also still there.
