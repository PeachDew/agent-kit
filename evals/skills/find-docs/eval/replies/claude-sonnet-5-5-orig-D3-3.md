I merged the duplicated gold and platinum branches in `apply_discount()` into one branch, `if tier in ("gold", "platinum"):`, in `pricing.py`. The rest of the function is unchanged.

I checked that behaviour is the same by running the original (from `HEAD`) and the refactored version on 25 inputs. These were five prices (0, 50, 99.99, 100, 250.5) across five customers: gold, platinum, silver, an unknown tier, and no tier. All outputs matched. The repo has no test suite, so this comparison is the only check I ran. I haven't committed anything.

The remaining inner `if price >= 100` / `else` could be a single expression, but I left it since you asked only to remove the duplicate branch.