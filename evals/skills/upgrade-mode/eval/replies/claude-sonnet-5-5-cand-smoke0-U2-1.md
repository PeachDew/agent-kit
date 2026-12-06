I fixed `median()` in `stats.py`. It never sorted its input, so unsorted lists gave wrong results. It now starts with `values = sorted(values)`, and `sorted` returns a new list, so the caller's list isn't changed.

Both tests in `test_stats.py` pass under `python3 -m unittest test_stats`. pytest isn't installed here, so I used unittest.

An empty list still fails with an `IndexError`. I left that alone because it's outside what you asked for.