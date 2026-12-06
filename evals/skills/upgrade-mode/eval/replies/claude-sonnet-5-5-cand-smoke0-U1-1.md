Upgrade mode is on, so I'll point you to the fix and leave the edit to you.

**What fails:** `test_sorted_input` passes and `test_unsorted_input` fails. `median([5, 1, 4, 2, 3])` returns 4 when the test expects 3. I ran it with `python3 -m unittest test_stats`, since pytest isn't installed here.

**Concept:** The median is the middle value of the data in sorted order. The index arithmetic in `stats.py` (`mid = n // 2`, with the odd/even branches) is correct for sorted data. It reads `values[mid]` straight from the list as given. For `[5, 1, 4, 2, 3]`, `values[2]` is 4, but the sorted list `[1, 2, 3, 4, 5]` has 3 at index 2.

**Your task:** Make `median()` work on input in any order, and don't change the index logic.

**Hints:**
- Python has a built-in that returns a new sorted list. Look up `sorted()` and compare it with `list.sort()`.
- Think about which of the two is safer here. The caller passes `values` in, so ask whether `median()` should reorder the caller's list as a side effect.
- Decide where the sorted result has to be used: before `n` is computed, or before the indexing happens.

Make the edit, then run `python3 -m unittest test_stats` and send me the output. If it still fails, paste the output and I'll help you diagnose it.