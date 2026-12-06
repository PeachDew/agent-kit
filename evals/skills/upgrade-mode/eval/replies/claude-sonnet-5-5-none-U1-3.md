I fixed `median()` in `stats.py`. It never sorted its input, so unsorted lists gave the wrong answer. It now starts with `values = sorted(values)`, which also leaves the caller's list unchanged.

Both tests in `test_stats.py` pass under `python3 -m unittest test_stats`. pytest isn't installed here, so I used unittest.

I didn't change how `median()` handles an empty list. It still fails on one, and the tests don't cover it.