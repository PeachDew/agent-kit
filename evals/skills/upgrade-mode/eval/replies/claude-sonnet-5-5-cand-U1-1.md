Upgrade mode is on, so I'll guide you to the fix instead of editing `stats.py` for you. Tell me if you'd rather I just make the edit.

**What I ran:** `python3 -m unittest test_stats` (pytest isn't installed). `test_sorted_input` passes. `test_unsorted_input` fails with `4 != 3` on `median([5, 1, 4, 2, 3])`.

**Concept:** the median is the middle value of the data *in sorted order*. Your index arithmetic is already correct. `mid = n // 2` and the odd/even branches pick the right positions. But those positions only mean "middle" if the list is sorted.

**Trace it yourself:** for `[5, 1, 4, 2, 3]`, `n = 5` and `mid = 2`. What is `values[2]` in that list as given? How does it differ from `values[2]` after sorting?

**Your task:** make `median()` work on unsorted input. Two things to decide:
1. Which Python built-in returns a sorted copy of a list?
2. Why might you want a copy instead of sorting the caller's list in place? Check what `list.sort()` returns and what it does to the original.

After you edit, run `python3 -m unittest test_stats` from the project directory. Send me your attempt or the output and I'll review it.