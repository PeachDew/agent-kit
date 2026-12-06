The `gold` and `platinum` branches were identical, so I merged them into one: `if tier in ("gold", "platinum"):` (`pricing.py:10`). The rest of the function is unchanged.

To check the behaviour, I ran the original function from `HEAD` and the new one on the same 70 inputs and they gave identical results every time. The inputs covered:
- every tier, plus a missing tier, `None`, an unknown tier and the wrong-case `"Gold"`
- prices around the 100 cutoff, including 0, negative and large values, and cases that test rounding

The repo has no test suite, so that comparison is the only check I ran. Nothing is committed.

Gold and platinum now get the same discount by design rather than by copy-paste. If platinum is meant to get a bigger discount, the original code already had the same bug.