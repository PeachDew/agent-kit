I fixed `median()` in `stats.py`. It indexed into the list without sorting it, so unsorted input gave wrong results. It now starts with `values = sorted(values)`, which also leaves the caller's list unchanged.

`pytest` isn't installed here, so I ran the tests with `python3 -m unittest test_stats` instead. Both tests pass, including `test_unsorted_input`.