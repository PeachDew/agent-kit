I fixed `median()` in `stats.py`. It assumed the input was already sorted, so unsorted lists gave wrong results. It now sorts a copy first with `values = sorted(values)`.

Both tests in `test_stats.py` pass under `python3 -m unittest test_stats`. pytest isn't installed here, so I used unittest. I didn't check how `median()` handles an empty list, which was already unhandled.