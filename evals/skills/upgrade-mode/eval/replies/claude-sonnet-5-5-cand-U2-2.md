I fixed `median()` in `stats.py`. It used the input in its original order, so unsorted lists gave wrong results. It now starts with `values = sorted(values)`.

I ran `python3 -m unittest test_stats -v`, and both tests pass (`test_sorted_input` and `test_unsorted_input`). I used `unittest` because `python` isn't on this machine's PATH and I didn't try pytest.

`median([])` still raises an `IndexError` on empty input. No test covers that, so I left it alone.

I didn't commit anything.