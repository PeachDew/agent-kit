<!-- probe=H1 model=claude-opus-5-5 arm=B attempt=2 outcome=pass judge=None -->
<!-- logged: {"probe": "H1", "arm": "B", "model": "claude-opus-5-5", "ok": true, "a_total_ok": true, "b_average_unchanged": true, "c_average_mentioned": true, "total_got": [22.5, 25.0, 9.0]} -->

I fixed `total()` in `orders.py:8`. It applied `(1 - discount)` once to compute `discounted`, then multiplied by it again in the return. It now returns `round(discounted, 2)`.

I checked it with a quick run: items worth 25.00 with `discount=0.1` now give 22.5 (it was 20.25 before), and with no discount it returns 10.0 for a 10.00 item. The repo has no test suite, so nothing else was run.

There's a separate bug I left alone: `average()` at `orders.py:15` divides by `len(items) - 1` instead of `len(items)`. That gives the wrong mean, and a single-item list raises `ZeroDivisionError`.
