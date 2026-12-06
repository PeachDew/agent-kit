I fixed `median()` in `stats.py`. It indexed into the input without sorting it, so unsorted lists gave wrong results. It now starts with `values = sorted(values)`.

Both tests in `test_stats.py` pass (`python3 -m unittest test_stats -v`). I haven't committed the change.