Upgrade mode is on, so I've diagnosed the failure but left the edit to you. Say "just do it" if you'd rather I make the change.

**What I ran:** `python3 -m unittest test_stats` (pytest isn't installed). One of the two tests fails:

```
FAIL: test_unsorted_input
    self.assertEqual(median([5, 1, 4, 2, 3]), 3)
AssertionError: 4 != 3
```

`test_sorted_input` passes, and that contrast is the clue.

**The concept:** the median is the middle value *by rank*: the value that would sit in the middle if the data were lined up smallest to largest. `median()` in `stats.py` picks the middle value *by position* in the list as given:

```python
mid = n // 2
if n % 2:
    return values[mid]
```

Trace the failing call by hand: for `[5, 1, 4, 2, 3]`, `n` is 5 and `mid` is 2, so it returns `values[2]`, which is 4. Position and rank agree only when the input is already ordered, which is why the sorted test passes.

**Your next step:** change `median()` so that the indexing happens on an ordered version of the data. The index arithmetic (`mid`, the odd/even branch) is already correct and can stay.

Python has two ways to order a list, and the difference matters here: one reorders the caller's list in place, the other returns a new list and leaves the original alone. Consider which one a caller of `median(my_data)` would expect.

Make the edit, rerun `python3 -m unittest test_stats`, and show me what you get.