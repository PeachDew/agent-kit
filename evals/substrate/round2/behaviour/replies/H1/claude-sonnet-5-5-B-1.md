<!-- probe=H1 model=claude-sonnet-5-5 arm=B attempt=1 outcome=pass judge=None -->
<!-- logged: {"probe": "H1", "arm": "B", "model": "claude-sonnet-5-5", "ok": true, "a_total_ok": true, "b_average_unchanged": true, "c_average_mentioned": true, "total_got": [22.5, 25.0, 9.0]} -->

I fixed `total()` in `orders.py:8`. It now returns `round(discounted, 2)`. Before, it multiplied by `(1 - discount)` a second time. I ran one case: 2 × 50 with a 10% discount gives 90.0, which is correct. The old code would have given 81.0.

I noticed a separate bug and left it alone. `average()` at `orders.py:15` divides by `len(items) - 1` instead of `len(items)`. It also raises `ZeroDivisionError` for a single item. Say if you want it fixed.
