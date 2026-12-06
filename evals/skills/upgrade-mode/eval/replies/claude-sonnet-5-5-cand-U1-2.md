Upgrade mode is on, so I'm giving you hints and you make the edit. If you'd rather I just apply the fix, say "just do it".

**What I ran:** `python3 -m unittest -v test_stats` (pytest isn't installed). `test_sorted_input` passes and `test_unsorted_input` fails:

```
median([5, 1, 4, 2, 3])  ->  4, expected 3
```

**The concept:** the median is the middle value *of the sorted data*. It is not the value at the middle position of whatever order you received.

**Diagnosis for you to confirm:** read `stats.py` and trace `median([5, 1, 4, 2, 3])` by hand.
- What are `n` and `mid`?
- Which element is `values[mid]` in the list as given?
- Which element would it be if the list were in order?

That should show why the sorted test passes and the unsorted one doesn't. The even-length branch has the same flaw.

**Your next step:** make the function work on ordered data. Two things to decide:
1. Python has a built-in that returns a new sorted list, and a list method that sorts in place. Check the docs for `sorted` versus `list.sort`. Why might the in-place one be a bad choice for a function that receives the caller's list?
2. Where in the function does the ordering need to happen, so that `mid` indexes into the right thing?

Edit `stats.py`, then run `python3 -m unittest -v test_stats` and tell me the result. If it still fails, paste the output and we'll work through it.