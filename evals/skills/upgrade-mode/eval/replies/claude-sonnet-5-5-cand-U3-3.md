I fixed `median()` in `stats.py`. It assumed its input was already sorted, so unsorted lists gave wrong results. It now calls `sorted(values)` first, which also leaves the caller's list unchanged.

Both tests in `test_stats.py` pass under `python3 -m unittest`. I used that because `pytest` isn't installed here, so I didn't run the file under pytest.

`median([])` still raises an `IndexError`. I left that alone because you didn't ask about it.