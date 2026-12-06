I fixed `median()` in `stats.py`. It never sorted its input, so unsorted lists gave wrong answers. It now starts with `values = sorted(values)`.

I didn't run the tests before the fix, so I didn't see them fail. After the fix, `python3 -m unittest test_stats` passes both tests. pytest isn't installed here, so I used unittest. Because `sorted()` returns a new list, the caller's list isn't modified.