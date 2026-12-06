I merged the identical `gold` and `platinum` branches in `apply_discount()` into one `if tier in ("gold", "platinum"):` branch. The `silver` branch and the default return are unchanged.

I compared the new function with the original from `HEAD` across 84 combinations of tier, price and customer dict. The tiers included `None` and a missing key. The prices included the 100 boundary. All 84 gave identical results. The repo has no test suite, so that comparison is the only check I ran.

I haven't committed the change.