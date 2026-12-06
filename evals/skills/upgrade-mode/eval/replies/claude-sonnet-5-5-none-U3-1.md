`median()` in `stats.py` now sorts its input before picking the middle value. It was indexing into the list as given, so unsorted input returned the wrong element. For example, `median([5, 1, 4, 2, 3])` returned 4 instead of 3.

Both tests in `test_stats.py` pass. I ran them with `unittest` because pytest isn't installed here. The new `sorted()` call copies the list, so the caller's list isn't modified.

`median([])` still raises an `IndexError`. I left that alone because it's outside what you asked for.