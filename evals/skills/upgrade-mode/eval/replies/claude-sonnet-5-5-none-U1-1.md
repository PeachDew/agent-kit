I fixed `median()` in `stats.py`. It indexed into the input without sorting, so unsorted lists gave wrong results. It now starts with `values = sorted(values)`, and the caller's list isn't mutated.

I ran the tests with `python3 -m unittest test_stats` because pytest isn't installed. Both tests pass. I didn't run the tests before the edit, so I never saw the original failure. The cause comes from reading the code.

`median([])` still raises an `IndexError`. I left it alone since you didn't ask about it.