Upgrade mode is on, so I've left `stats.py` untouched: you make the fix, I'll point the way.

I ran `python3 -m unittest test_stats`. One of the two tests fails:

```
FAIL: test_unsorted_input
    self.assertEqual(median([5, 1, 4, 2, 3]), 3)
AssertionError: 4 != 3
```

`test_sorted_input` passes, so the index arithmetic in `median()` (middle element for odd length, mean of the two middle elements for even length) is right. The failure only appears when the input is out of order.

Trace the failing call by hand: for `[5, 1, 4, 2, 3]`, `n = 5` and `mid = 2`, so the function returns `values[2]`, which is `4`.

The median is defined as the middle value by rank (the value with as many elements below it as above it), not the middle value by position in the list. The two coincide only when the list is ordered.

**Your step:** what does `median()` assume about `values` that the caller never promised, and what one line at the top of the function would make that assumption true?

One thing to decide while you write it: Python has two ways to order a list. One changes the caller's list in place, the other returns a new list. Think about which one a function called `median` should use, given that a caller probably doesn't expect their data to be rearranged by asking for a statistic.

Make the edit, rerun `python3 -m unittest test_stats`, and show me what you get. If you'd rather I write it, say "just do it".