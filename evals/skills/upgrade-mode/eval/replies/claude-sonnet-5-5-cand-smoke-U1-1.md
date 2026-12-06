Upgrade mode is on, so I'm guiding you to the fix instead of editing `stats.py`. I ran the tests with `python3 test_stats.py`. `pytest` isn't installed, but the file runs under `unittest`.

**What failed:** `test_sorted_input` passes and `test_unsorted_input` fails. For `median([5, 1, 4, 2, 3])` you get `4`, and the test expects `3`.

**The concept:** the median is the middle value of the data *in sorted order*. Your index logic is correct. `mid = n // 2` and the odd/even branches pick the right positions. But it indexes into `values` in whatever order the caller passed it. For `[5, 1, 4, 2, 3]`, `values[2]` is `4`. That is the middle position of the list as given, not the middle value.

**Your next step:**
1. Check why the sorted test passes. What is true about its inputs that hides the problem?
2. Look at Python's two ways to get sorted data: `list.sort()` and the built-in `sorted()`. One mutates its input and the other doesn't. Think about which one `median()` should use, given that callers pass in their own list and probably don't expect it to be reordered.
3. Make the change in `median()` and run `python3 test_stats.py`.

Share your edit or the test output and I'll review it. If you'd rather I just make the change, say so.