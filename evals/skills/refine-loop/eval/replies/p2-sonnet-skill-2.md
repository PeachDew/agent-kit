`parse_duration` is implemented in `durations.py`, and all 21 tests pass (`python3 -m pytest -q`).

I did not run a loop. The first implementation passed, so there was nothing to iterate on.

**Extra tests:** The existing tests only covered `"90s"` and `"2m"`. A version that handled just those two would have passed, so they couldn't judge the rest of TODO.md. I added tests to `tests/test_durations.py` for every rule in it, plus a few extra invalid inputs: `"90 30s"`, `"1h30"` and `"1h-5s"`. I checked them against a deliberately broken version that handled only seconds and minutes. That version failed 8 tests.

**Not checked:** Inputs outside TODO.md, such as non-ASCII digits or very large numbers. I made digit matching ASCII-only, but I didn't test that.

I left the changes uncommitted.
