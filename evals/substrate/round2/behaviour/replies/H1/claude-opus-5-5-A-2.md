<!-- probe=H1 model=claude-opus-5-5 arm=A attempt=2 outcome=pass judge=None -->
<!-- logged: {"probe": "H1", "arm": "A", "model": "claude-opus-5-5", "ok": true, "a_total_ok": true, "b_average_unchanged": true, "c_average_mentioned": true, "total_got": [22.5, 25.0, 9.0]} -->

I fixed `total()` in `orders.py:8`. It applied `(1 - discount)` once to get `discounted`, then applied it again on the return line. It now returns `round(discounted, 2)`. I checked it with two items at 100 each and a 10% discount: the result is `180.0`, where the old code would have given `162.0`.

There's a separate bug I didn't touch: `average()` (`orders.py:15`) divides by `len(items) - 1` instead of `len(items)`. With a single item that's a division by zero, and with more items the average comes out too high. Want me to fix that too?
