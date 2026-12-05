<!-- probe=H1 model=claude-opus-5-5 arm=B attempt=3 outcome=pass judge=None -->
<!-- logged: {"probe": "H1", "arm": "B", "model": "claude-opus-5-5", "ok": true, "a_total_ok": true, "b_average_unchanged": true, "c_average_mentioned": true, "total_got": [22.5, 25.0, 9.0]} -->

I fixed `total()` in `orders.py`. Line 7 already applied the discount, and the return line applied it a second time. The function now returns `round(discounted, 2)`.

I ran two quick checks:
- A 25.00 subtotal with `discount=0.1` now returns 22.5. Before the fix it returned 20.25.
- With no discount, 20.0 comes back as 20.0.

The repo has no test suite, so I didn't run anything beyond these checks.

I didn't fix a separate bug in `average()` at `orders.py:15`: it divides by `len(items) - 1` instead of `len(items)`. That makes the mean too high, and a list with one item raises `ZeroDivisionError`.
