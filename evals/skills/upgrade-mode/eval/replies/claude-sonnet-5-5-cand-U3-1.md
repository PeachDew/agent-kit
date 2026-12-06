`median()` in `stats.py` assumed its input was already sorted. I added `values = sorted(values)` at the start of the function, so unsorted input now works.

`pytest` isn't installed here, so I ran the tests with `python3 -m unittest test_stats` instead. Both tests pass, including `test_unsorted_input`, which was the failing one.

Empty input still isn't handled. `median([])` raises `IndexError`. I left it alone because you only asked about the failing test.