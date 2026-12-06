Upgrade mode is on, so I'll guide you to the fix and leave the edit to you. I ran the tests (`python3 -m unittest -v`). `test_sorted_input` passes and `test_unsorted_input` fails.

**What the failure says:** `median([5, 1, 4, 2, 3])` returned `4`, and the test expects `3`.

**Concept: the definition of a median.** The median is the middle value of the data *in sorted order*. The index arithmetic in `stats.py` (`mid = n // 2`, the odd/even split) is a correct way to find the middle position. It only gives the right value if the list is already sorted.

**Try this:**
1. Trace `[5, 1, 4, 2, 3]` through `median` by hand. Check `n`, `mid`, and which element `values[mid]` picks. Does that match the `4` in the failure?
2. Decide what the function needs before it indexes into the list.
3. Look up the difference between `list.sort()` and the built-in `sorted()` in the Python docs. Think about which one suits `median`, given that callers pass in their own list. (Hint: one of them changes the caller's data.)

Make the change in `stats.py`, then run `python3 -m unittest -v` and paste the output or your diff here. I'll review it. If you'd rather I make the edit, say "just do it".