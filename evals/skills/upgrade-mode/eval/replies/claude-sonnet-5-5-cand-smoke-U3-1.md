`median()` in `stats.py` now sorts its input first. It assumed the list was already sorted, so unsorted input gave wrong results. I didn't see the original failure, because `python` isn't on the PATH here. After the change, both tests in `test_stats.py` pass under `python3 -m unittest`.

An empty list will still raise an `IndexError`. I left that alone since you didn't ask about it.