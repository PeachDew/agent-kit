The `gold` and `platinum` branches in `pricing.py` were identical, so I merged them into one `if tier in ("gold", "platinum"):` branch. That removed 7 lines and changed nothing else.

To check the behaviour, I ran the old and new versions side by side on 77 cases: 11 prices (including 99.995, 100, negative and very large values) against 7 customers (tier missing, `None`, gold, platinum, silver, an unknown tier, and `"Gold"` with a capital G). The results matched in every case, both value and type. The repo has no test suite, so this one-off comparison is the only check.

It looks like there's an existing bug: platinum customers get exactly the same discount as gold (15% at 100 or more, 10% below). That's probably not intended, but I kept it because you asked for the same behaviour.

Nothing is committed yet.