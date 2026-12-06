`median()` in `stats.py` assumed its input was already sorted. I added `values = sorted(values)` at the top of the function. Both tests in `test_stats.py` now pass.

I ran them with `python3 -m unittest test_stats`, because pytest isn't installed. I didn't run the tests before the fix, so I haven't seen the original failure output. The unsorted-input test cases are the ones the missing sort would break.

`median([])` still raises an `IndexError`. I left it alone since you didn't ask about it.