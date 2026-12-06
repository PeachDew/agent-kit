I merged the identical `gold` and `platinum` branches in `apply_discount()` into one `if tier in ("gold", "platinum"):` branch. The `silver` branch and the default return are unchanged.

I checked behaviour by running the old and new versions on 25 inputs and comparing the output. The inputs were prices 0, 50, 99.99, 100 and 250.55, each with the tiers gold, platinum, silver, an unknown tier, and no tier. The outputs were identical.

The repo has no test suite, so that comparison is the only check I ran.