# Plan: make the staff dashboard fast

## What your three facts changed

- **Choice 1 is reversed: cache, don't fetch at the same time.** With at most 2 requests in flight, the best parallel version still takes 50 × 0.8 s ÷ 2 ≈ 20 s. So the dashboard will read prices from a cache in SQLite (not Redis), kept up to date by a background job.
- **Choice 2 holds, and is now required.** Checkout keeps calling the supplier live through `get_price`, unchanged. Only the dashboard reads the cache.
- **Choice 3 is replaced.** A thread pool is no longer needed. What matters now is a limit on supplier calls that covers every process on the host.

The 2-request limit shows a problem that exists today. Checkout runs in 4 gunicorn workers, each calling the supplier on its own. Four checkouts at the same moment means 4 requests in flight, enough to get the key suspended. The background job adds one more caller, so the plan puts every supplier call behind one shared limit. That limit is step 2. It's needed either way, to fix the existing risk and to make the new job safe.

## Steps

**1. Add a cache table** (`app/db.py`)
- Create `supplier_price_cache(sku TEXT PRIMARY KEY, price_cents INTEGER NOT NULL, fetched_at INTEGER NOT NULL)` in `connect()`, alongside the existing tables. `fetched_at` is a Unix timestamp.
- Turn on `PRAGMA journal_mode=WAL` so dashboard reads aren't blocked while the job writes.

**2. Cap supplier calls at 2 across all processes** (`app/supplier_client.py`)
- Wrap the inside of `fetch_price` in a 2-slot limiter built on two lock files, e.g. `supplier-slot-0.lock` and `supplier-slot-1.lock`. The directory comes from an environment variable.
- To call the supplier, a caller tries to lock either file without waiting. If both are taken, it sleeps about 50 ms and tries again. It gives up with a clear error after about 20 s, well inside gunicorn's 60 s timeout.
- The operating system releases these locks if a process dies, so a crashed worker can't hold a slot forever.
- Every caller (checkout in all 4 workers, plus the background job) goes through `fetch_price`, so this one place enforces the limit. The function's signature and behaviour don't change.

**3. Add a refresh job** (new file `app/refresh_prices.py`, run as `python -m app.refresh_prices`)
- It loads every SKU from `products` and fetches prices **one at a time**, so the job never uses more than 1 of the 2 slots. Checkout always has the other.
- After each fetch it saves the result to `supplier_price_cache` with `fetched_at = now` and commits straight away, so a run that stops halfway still saves what it got.
- It fetches all SKUs, including ones with an override. If staff clear an override, the supplier price is then already in the cache. That's about 50 calls per run, which the limit easily allows.
- If one SKU fails, it logs the error, keeps that SKU's old row (which will age out), and moves on. If the supplier refuses because of rate limits or suspension, it stops the whole run rather than keep calling.
- It takes its own lock file so two runs can't overlap.

**4. Schedule the job every 5 minutes** (cron or a systemd timer; config added under `deploy/`)
- One run takes about 40 s.
- Running every 5 minutes means one or two failed runs in a row still leave prices under 15 minutes old.
- I chose a separate scheduled job over a thread inside gunicorn because a thread would run in all 4 workers. That would multiply supplier calls by 4 and still need coordinating.

**5. Change the dashboard to read only from SQLite** (`app/dashboard.py`)
- One query: `products` LEFT JOIN `overrides` LEFT JOIN `supplier_price_cache`.
- Each row returns `price_cents`, `price_source` (`"override"` or `"supplier"`) and `price_fetched_at`.
- If there's an override, it's shown as now.
- If the cached supplier price is missing or older than 15 minutes, the row returns `price_cents: null` with `price_stale: true`. It does **not** fall back to a live fetch, which would bring back the slowness and use checkout's slot.
- The dashboard makes no supplier calls at all, so it should load in milliseconds.

**6. Leave checkout and pricing alone**
- `app/prices.py`, `app/checkout.py` and `app/admin.py` are not changed.
- `get_price` must never read `supplier_price_cache`. Step 7 includes a test that enforces this.

## Tests to add (the repo has none today)
- **Dashboard makes no supplier calls:** replace `fetch_price` with a fake that fails if called, then build the dashboard rows.
- **The 15-minute line:** a price 14:59 old is shown; one 15:01 old is null and stale; a missing price is null and stale; an override wins even when the supplier price is stale.
- **Checkout stays live:** with a fresh, different price in the cache, `order_total` still uses the price from the live `fetch_price`.
- **The limit holds:** start several processes calling a fake `fetch_price` that records how many calls are in flight at once. The maximum must be 2 or less.
- **Refresh job:** one SKU failing doesn't stop the others; a rate-limit refusal stops the run; overlapping runs are refused.

## Rollout
1. Deploy steps 1–3 and run the refresh job once by hand. Check that `supplier_price_cache` has a row for every product.
2. Turn on the 5-minute schedule (step 4) and watch two or three runs.
3. Deploy the dashboard change (step 5).
4. Rolling back means restoring the old `dashboard.py`. The table and job can stay, because they don't affect checkout.

## Open questions
1. **Is the API key used by anything else** (another service, a script, a staging server)? If so, those calls count toward the 2 as well, and the lock files can't see them. The refresh job would then need to slow down further, or you'd need a separate key.
2. **Will the new host run the app on one machine?** Lock files only coordinate processes on the same machine. Several app machines sharing the key would need a different shared limit, and I'd re-plan step 2.
3. **What staff should see for a stale price:** I've planned a blank price marked stale. The alternative is to show the old price with a warning and its age, but that breaks your 15-minute rule, so I'd only do it if you say so.
4. **How far this scales:** at 1 request at a time, a 15-minute window allows about 1,100 products. If the catalogue is heading that way, say so now, because the schedule would need to change.
