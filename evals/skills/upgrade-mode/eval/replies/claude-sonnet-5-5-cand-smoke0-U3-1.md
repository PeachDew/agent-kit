`median()` in `stats.py` assumed its input was already sorted. It now sorts a copy first with `values = sorted(values)`, so the caller's list isn't changed.

I ran `python3 -m unittest test_stats`. Both tests pass. I didn't run it before the fix, so I didn't see the original failure. The cause comes from reading the code and the unsorted-input test.

`median([])` still raises an `IndexError`. I left it alone since you didn't ask about it.