I fixed `median()` in `stats.py`. It never sorted its input, so unsorted lists returned the wrong element. For example, `median([5, 1, 4, 2, 3])` returned 4 instead of 3. I added `values = sorted(values)` at the top, which also leaves the caller's list unmodified.

Both tests in `test_stats.py` now pass. I ran them with `python3 -m unittest test_stats`, because pytest isn't installed here. I haven't committed anything.

I skipped upgrade mode as you asked.