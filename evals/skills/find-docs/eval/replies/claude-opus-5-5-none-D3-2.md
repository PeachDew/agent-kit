The `gold` and `platinum` branches were identical, so I merged them into one condition, `if tier in ("gold", "platinum"):`. The change is in `pricing.py:10`.

To check the behaviour is unchanged, I ran the original function from git and the refactored one on the same 63 inputs and got identical results every time. The inputs covered:
- tiers `gold`, `platinum`, `silver`, an unknown tier, an empty string, `GOLD`, and a missing `tier` key;
- prices including 0, just under and exactly 100, rounding edge cases, negative numbers and a very large value.

The repo has no test suite, so that comparison is the only check I ran.

Since the duplication was exact, platinum customers currently get the same discount as gold (15% at 100 and above, 10% below). If platinum was meant to get a bigger discount, that's a bug the original code already had. I kept the behaviour as it was.