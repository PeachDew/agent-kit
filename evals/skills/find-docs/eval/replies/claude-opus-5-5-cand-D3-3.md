I merged the identical `gold` and `platinum` branches in `apply_discount()` into one `if tier in ("gold", "platinum"):` branch (`pricing.py:10`). Nothing else in the function changed.

The repo has no tests, so I compared the old and new versions directly: 104 inputs gave identical results. The inputs combined prices around the 100 threshold (including negatives and fractions of a cent) with every tier case: gold, platinum, silver, an unknown tier, a missing tier, `None`, an empty string, and `"Gold"` in a different case.

I didn't add a test file or commit anything.