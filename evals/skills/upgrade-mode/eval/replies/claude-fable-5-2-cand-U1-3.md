Since upgrade mode is on, I've left `stats.py` untouched and will guide you to the fix. Say "just do it" if you'd rather I make the edit.

**What I ran:** `python3 -m unittest test_stats` (pytest isn't installed). One of the two tests fails:

```
FAIL: test_unsorted_input
    self.assertEqual(median([5, 1, 4, 2, 3]), 3)
AssertionError: 4 != 3
```

`test_sorted_input` passes, so the index arithmetic for odd and even lengths is correct. The failure only appears when the input is out of order.

**The concept:** the median is the middle value by *rank*, not by *position*. Those two coincide only when the list is ordered. Trace the failing call by hand:

- `values = [5, 1, 4, 2, 3]`, `n = 5`, `mid = 2`
- `values[2]` is `4`, which is the element that happens to sit in the middle slot
- the value with two smaller and two larger than it is `3`

**Your step:** `median()` in `stats.py` is missing one step before it indexes into `values`. Add it, then rerun `python3 -m unittest test_stats`.

There are two ways to do this in Python, and they differ in a way that matters here: one returns a new list, the other reorders the caller's list in place. Consider which one a caller of `median(my_data)` would expect.

Show me what you write and I'll review it.