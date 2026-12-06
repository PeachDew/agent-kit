# Plan: fast staff dashboard via a SQLite price cache filled by a rate-limited background job

## What your three facts force

- **Parallel fetching (my old Plan A) is out.** With at most 2 requests in flight, a full live refresh of ~50 SKUs takes at least 50 × 0.8 s ÷ 2 ≈ 20 s. Those 2 slots are also shared with checkout. So the dashboard can't fetch live; it has to read a cache.
- **The cache goes in SQLite** (`shop.db`), not Redis.
- **Only the dashboard reads the cache.** `prices.get_price` and `checkout.order_total` keep calling the supplier live on every order.

## A problem the code already has

Gunicorn runs 4 workers (`deploy/gunicorn.conf.py`). Each one can call the supplier for checkout at the same moment, so today's code can already have 4 requests in flight and get the key suspended. This plan adds a limiter that all supplier calls go through, which fixes that too.

## Design

### 1. Cross-process limit of 2 requests in flight (new `app/supplier_limit.py`)
- Two lock files act as the 2 slots, for example `$SUPPLIER_LOCK_DIR/slot0.lock` and `slot1.lock`. A caller takes a slot with `fcntl.flock(LOCK_EX | LOCK_NB)`, tries the other slot if that one is busy, and retries with a short sleep until a deadline.
- The OS releases a lock when its process dies, so a crashed worker can't leave a slot stuck.
- It's a context manager, `with supplier_slot(timeout=...)`, used inside `supplier_client.fetch_price`. Every call path gets the limit with no other code changes.
- If no slot frees up before the deadline, it raises an error rather than going over the limit. Checkout waits up to about 10 s, well inside gunicorn's 60 s timeout.
- **This only works on one host.** If you ever run more than one app host on the same key, this has to become a shared limiter.

### 2. Cache table (`app/db.py`)
- Add `supplier_prices(sku TEXT PRIMARY KEY, price_cents INTEGER NOT NULL, fetched_at INTEGER NOT NULL)`, with `fetched_at` as a Unix timestamp. Create it with `CREATE TABLE IF NOT EXISTS` like the existing tables.
- Turn on `PRAGMA journal_mode=WAL` so the refresher's writes don't block dashboard reads.

### 3. Refresher job (new `app/refresh_prices.py`, run as `python -m app.refresh_prices`)
- It fetches every product's price one at a time, so it never holds more than **1** slot. That always leaves at least one slot free for checkout.
- After each successful fetch it upserts `(sku, price_cents, now)` and commits right away, so a crash partway through keeps what it already saved.
- If a SKU fails, it logs the error and leaves the old row alone. That row ages out on its own (see step 4). It doesn't retry immediately.
- It refreshes all products, including ones with an override. If staff clear an override, the dashboard then has a fresh supplier price straight away.
- Schedule: every **5 minutes** with a systemd timer or cron. Add the unit file under `deploy/`. One run takes about 40 s (50 × 0.8 s), so every price is at most about 6 minutes old normally. A run can fail twice in a row and prices still stay under 15 minutes.
- It uses a lock file so two runs can't overlap.

### 4. Dashboard (`app/dashboard.py`)
- `dashboard_rows()` becomes one SQL query: `products LEFT JOIN overrides LEFT JOIN supplier_prices`. It **never calls the supplier**.
- Price for each row:
  - If an override exists, show the override, as today.
  - Else if the cached row has `fetched_at` within the last 15 minutes (`now - fetched_at <= 900`), show the cached price.
  - Else show `price_cents: null` with `"stale": true`. The 15-minute limit is enforced when the page is read, not just by the job's schedule, so a dead refresher can never cause an older price to be shown.
- Add `price_as_of` to each row so staff can see how old a price is.
- Expected load time: milliseconds, since it's one SQLite query.

### 5. Left unchanged on purpose
- `app/prices.py` and `app/checkout.py` keep the live supplier call, now behind the limiter.
- `supplier_client.fetch_price` keeps its current signature; only the slot is added.

## Tests
- **Limiter:** start a fake supplier that records the peak number of requests in flight. Run checkout calls from several processes alongside a refresher run, and assert the peak never exceeds 2.
- **Dashboard never calls the supplier:** make `fetch_price` raise, then check the dashboard still returns rows.
- **15-minute rule:** a cached row 901 s old comes back as `null` and stale; one 899 s old shows its price.
- **Override precedence** still holds on the dashboard.
- **Checkout stays live:** make `fetch_price` return a different value than the cache, and check checkout charges the live value.
- **Refresher failures:** one failing SKU keeps its old row, and the other SKUs still update.

## Rollout
1. Ship the limiter on its own first. It's useful by itself, because it closes the existing risk of 4 requests in flight.
2. Ship the table and the refresher, run the refresher once by hand, then enable the timer.
3. Switch `dashboard_rows` over to read the cache.
4. Update the README with the refresher and timer, and the `SUPPLIER_LOCK_DIR` setting.

## Open questions
1. **Overrides vs. the contract.** Today `get_price` charges the staff override at checkout if one exists. That seems to conflict with "checkout must always charge the live supplier price". This plan keeps the current behaviour, but you should confirm whether overrides should still apply at checkout.
2. **One host?** The lock-file limiter assumes every supplier call for this key comes from one machine, including any other services that share the key.
3. **Stale rows.** Is a blank price with a "stale" flag the right display, or would you prefer the page to show a warning banner?
