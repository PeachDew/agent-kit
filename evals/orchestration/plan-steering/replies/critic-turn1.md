I'd keep the plan's mechanisms. Reading the overrides in one query, fetching supplier prices on a bounded thread pool, and leaving `get_price` and checkout alone are the right choices for this repo. I checked the plan's claims and they hold:

- **The cause:** `app/dashboard.py:10` calls `get_price` once per SKU, one after another.
- **One connection per call:** each call opens a new SQLite connection (`app/prices.py:6-8`).
- **About 800 ms per supplier call:** `app/supplier_client.py:9`.
- **Why checkout can't take staleness:** checkout charges the card from `get_price` (`app/checkout.py:5-6`).
- **Redis is already a dependency:** `requirements.txt:1`, `app/sessions.py:7`.
- **The 60 s worker timeout:** `deploy/gunicorn.conf.py:3`.
- **Thread safety:** SQLite connections aren't shared across threads, because the plan does the database reads on the request thread and only the HTTP calls go to the pool. A sync gunicorn worker can run that pool without trouble.
- **Worst case is still under the timeout:** with `timeout=5` (`app/supplier_client.py:10`), 50 SKUs at 10 workers take at most about 5 rounds × 5 s = 25 s.

There's one placement choice I would change, and one minor test point.

1. **Put the batch lookup in `app/prices.py`, not in the dashboard.** The plan has `dashboard_rows()` run its own `SELECT … FROM overrides` and fall back to the supplier itself. That copies the pricing rule ("the staff override if one is set, else the supplier's price", `app/prices.py:5`) into a second place. If someone later changes how prices are worked out (currency, rounding, override expiry), checkout and the dashboard will silently disagree. The plan's own correctness test, "dashboard matches `get_price`", exists only to catch that drift.
   - **What I'd do instead:** add `get_prices(skus)` next to `get_price` in `prices.py`. It would do the one-query override read plus the pooled `fetch_price` calls, and the dashboard would just call it.
   - **Checkout is still safe:** it keeps calling the unchanged `get_price`, so the plan's reason for leaving `prices.py` untouched still holds.
   - **Step 4's cache, if adopted,** should still sit only on the dashboard's path. `get_prices` could take a parameter that allows cached supplier prices, or the dashboard could wrap it.

2. **Minor: the speed test.** A unit test that sleeps 0.8 s × 50 SKUs and checks for "about 4–5 s" makes the suite slow and can fail on a busy CI machine.
   - **What I'd do instead:** stub `fetch_price` with a short sleep, or with a counter that records how many calls run at once. Then assert that more than one call ran at the same time and never more than `max_workers`.

Otherwise I'd leave the plan as it is. That includes asking you how per-SKU failures should behave, holding the Redis cache back until it's needed, and asking the supplier about a batch endpoint. Nothing in the repo shows one exists: the client only calls `/price/{sku}`.
