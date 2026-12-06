I merged the identical `gold` and `platinum` branches in `pricing.py:10` into one: `if tier in ("gold", "platinum"):`. The rest of the function is unchanged.

**Check:** the repo has no tests, so I ran the old and new versions side by side on 168 inputs. These covered every tier, including a missing tier, `None`, `"Gold"` and `""`, and prices around the 100 threshold, rounding edges, zero, negative and very large values. Both versions returned the same result every time.

**One difference in theory:** a tuple membership check (`in`) tests whether two objects are the same object before testing `==`, so the two versions could only differ for an unusual `tier` object that does not equal itself. A real tier is a string or `None`, so this cannot happen.

**Not changed:** `platinum` gets exactly the same discount as `gold`. The duplicated code suggests that was intended, but it might be a copy-paste mistake. Worth confirming with whoever owns the pricing rules.

I haven't committed anything.