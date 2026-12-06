`median()` in `stats.py` assumed its input was already sorted, so the unsorted cases in `test_stats.py` failed. I added `values = sorted(values)` at the top. It sorts a copy, so the caller's list isn't changed.

I ran the tests with `python3 -m unittest test_stats`, since pytest isn't installed. Both tests pass. I didn't see the original failure output before the fix.

`median([])` still raises an `IndexError`. I left it alone because you didn't ask about it.