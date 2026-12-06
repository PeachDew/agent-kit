# Plan: make the staff dashboard fast with a SQLite price cache

## Something you should know first

Checkout can **already** break the 2-in-flight limit today. gunicorn runs 4 workers (`deploy/gunicorn.conf.py:2`), and each checkout calls the supplier once per line in the cart. Four checkouts at once, or one slow dashboard load plus three checkouts, means 3–4 requests in flight. Adding a background refresher without a shared limit would make this worse. So the plan starts with one limit that every supplier call must go through.

## How it works

1. **A cross-process limiter on every supplier call.** Two lock files (`slot-0.lock`, `slot-1.lock`) in a local directory set by `SUPPLIER_LOCK_DIR`. A caller takes a free slot with a non-blocking `fcntl.flock`, makes the HTTP call, and releases the slot. If a process crashes, the OS releases its lock, so a dead worker can't leak a slot. This doesn't use Redis or any new service. It does assume all callers run on **one host**; see the risks section.
2. **A `supplier_prices` table in SQLite**: `sku TEXT PRIMARY KEY, price_cents INTEGER NOT NULL, fetched_at INTEGER NOT NULL` (unix seconds). `fetched_at` is the time just **before** the request goes out, so the recorded age is never younger than the real age.
3. **A refresher that runs outside gunicorn.** `python -m app.refresh_prices` runs every 5 minutes from cron or a systemd timer. It fetches SKUs **one at a time, using one slot**, so the second slot is always free for checkout. At about 50 SKUs × 0.8 s, a run takes about 40 s. That puts the worst-case cache age at about 6 minutes, well under 15. A `refresh.lock` flock stops two runs from overlapping.
4. **The dashboard reads only SQLite and never calls the supplier.** For each product it shows the override if one is set (read live, as today), otherwise the cached price. If a row is missing or older than 15 minutes, it returns `price_cents: null, stale: true` instead of the old number. It does not fall back to a live fetch, because that would bring back the slow page and use up slots. Expected load time is milliseconds.
5. **Checkout keeps its behaviour.** It still calls `get_price()` and still fetches live, and never reads the cache. Its only change is that its supplier call now goes through the limiter.

## File-by-file changes

| File | Change |
|---|---|
| `app/supplier_limiter.py` (new) | `slot(timeout_s)` context manager over the two flock files. Polls with a short sleep until a slot frees up or `timeout_s` runs out, then raises `SupplierBusy`. |
| `app/supplier_client.py` | `fetch_price()` makes its HTTP call inside `supplier_limiter.slot()`. Putting it here, not in the callers, means no code path can skip the limit. |
| `app/db.py` | Create the `supplier_prices` table. Turn on `PRAGMA journal_mode=WAL` so the refresher's writes don't block dashboard and checkout reads. |
| `app/refresh_prices.py` (new) | Takes `refresh.lock` and lists the SKUs. For each one it fetches, then upserts that row and commits straight away, so a failure partway through keeps the rows already done. If one SKU fails, it logs and moves on, and the old row keeps ageing. If it gets 429/403 or several errors in a row, it **stops the whole run** so it doesn't push the key toward suspension. |
| `app/dashboard.py` | Replace the `get_price()` loop with one SQL query: `products LEFT JOIN overrides LEFT JOIN supplier_prices`. Add `price_as_of` and `stale` to each row. |
| `app/prices.py`, `app/checkout.py` | No changes. |
| `deploy/` | Add a cron entry or systemd timer for the refresher, and set `SUPPLIER_LOCK_DIR` the same for gunicorn and the refresher. |
| `README.md` | Document the refresher, the 15-minute rule, and the fact that only the dashboard uses cached prices, because of the contract. |

## Rollout

1. Ship the limiter on its own first. It fixes the existing over-limit risk and changes nothing else.
2. Ship the table and the refresher. Let a few runs complete and check that every row's `fetched_at` is recent.
3. Switch the dashboard to read from the cache.

## Tests

- **Limiter:** start 6 processes that call a fake `fetch_price` and record how many are in flight. Assert the maximum is ≤ 2. Kill a process while it holds a slot and assert the slot comes free.
- **Checkout stays live:** with a fresh cached price of 100 and the supplier returning 120, `order_total` must charge 120.
- **Dashboard never calls the supplier:** make `fetch_price` raise and assert `dashboard_rows()` still succeeds.
- **15-minute rule:** a row 14m59s old is shown; a row 15m01s old comes back `stale: true, price_cents: null`; an override always wins, whatever the cache age.
- **Refresher:** it holds at most one slot at a time, stops on 429/403, and keeps old rows when individual SKUs fail.

## Risks and decisions for you

- **Checkout can now fail fast when both slots are busy.** I'd set `timeout_s` to about 5 s, after which checkout returns a retryable error. Today it would just send the request and risk the key. Please confirm that trade-off is acceptable.
- **One host only.** flock only coordinates processes on the same machine. If the new host runs gunicorn on more than one machine, or the same API key is used anywhere else (staging, scripts), the limit has to be enforced somewhere shared. Please tell me before the move.
- **Growth ceiling.** One sequential slot covers about 1,000 SKUs inside 15 minutes (0.8 s each). Beyond that the refresher needs the second slot, which would compete with checkout.
- **Response shape changes.** Dashboard rows gain `price_as_of` and `stale`, and `price_cents` can be `null`. The repo has no dashboard frontend, so whatever renders the page has to handle those fields.
