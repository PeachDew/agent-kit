# Revised plan: speed up the staff dashboard

This is still a plan only; I haven't changed any files.

## What the three facts change

- **No parallel fetching during the dashboard request.** With at most 2 requests in flight, a live dashboard fetch can't get below about 50 × 0.8 s ÷ 2 ≈ 20 s. Worse, it would hold both slots, so any checkout running at the same moment would push the key over the limit. So the dashboard must never call the supplier itself.
- **The 2-request limit already matters today, even before this change.** It applies to the whole API key, not to each process. There are 4 gunicorn workers (`deploy/gunicorn.conf.py:2`), and today a dashboard load in one worker plus checkouts in others can already have 3 or more requests in flight. Since breaking the limit gets the key suspended, the plan has to enforce it across all processes, not only in new code.
- **No Redis.** Cached prices go in a new SQLite table, and the cross-process limiter uses file locks rather than Redis.
- **Checkout stays live.** `get_price` and `order_total` still call the supplier every time. Only the dashboard reads the cached table.

## Design

**1. New table `supplier_prices`** (created in `app/db.py` next to the others):
```sql
CREATE TABLE IF NOT EXISTS supplier_prices (
  sku TEXT PRIMARY KEY, price_cents INTEGER NOT NULL, fetched_at INTEGER NOT NULL)  -- unix seconds
```
Also turn on `PRAGMA journal_mode=WAL` once, so the refresher's writes don't block dashboard reads.

**2. A limiter shared by every process, in `app/supplier_client.py`.** Create two lock files, e.g. `supplier-slot-0.lock` and `supplier-slot-1.lock`, in a directory set by an env var. `fetch_price` must hold one of them, via `fcntl.flock(LOCK_EX | LOCK_NB)`, for the whole HTTP call. It tries each slot, sleeps briefly if both are taken, and gives up after a bounded wait (e.g. 10 s) with an error rather than going over the limit. The OS releases the locks automatically if a worker crashes, so a slot can't get stuck. Because every supplier call goes through `fetch_price`, this protects checkout, the refresher, and anything added later.

**3. A background refresher, new file `app/refresh_prices.py`**, run as `python -m app.refresh_prices`:
- It goes through every SKU in `products` and fetches prices **one at a time**, so it never holds more than one slot and checkout always has at least one free. For each SKU it upserts `(sku, price_cents, now)`.
- It refreshes SKUs that have an override too, so that clearing an override shows a fresh supplier price right away.
- If one SKU fails, it logs the error and moves on. That row keeps its old `fetched_at` and will soon count as stale.
- It takes a single-run lock file at startup and exits if another run is still going, so runs never overlap.
- **Schedule:** cron or a systemd timer every **5 minutes**. One pass takes about 50 × 0.8 s ≈ 40 s. Running every 5 minutes means two failed runs in a row still leave prices under 15 minutes old. Running one at a time, a 15-minute window has room for about 1,000 SKUs, so the catalogue can grow a lot first.
- It runs outside gunicorn on purpose. A thread inside gunicorn would run once per worker (4 times over) and could be killed by worker restarts.

**4. `dashboard_rows()` rewritten (`app/dashboard.py`). It makes no supplier calls.** It opens one connection and runs one query:
```sql
SELECT p.sku, p.name, o.price_cents AS override, s.price_cents AS cached, s.fetched_at
FROM products p
LEFT JOIN overrides o USING (sku)
LEFT JOIN supplier_prices s USING (sku)
ORDER BY p.name
```
For each row:
- **Override present:** show it. Overrides are always read fresh, so a staff edit shows up immediately.
- **Cached price under 15 minutes old:** show it, plus `price_as_of` for staff to see.
- **Otherwise:** `price_cents: null`, `stale: true`. To keep the 15-minute rule, an older price is never shown; the row says the price is unavailable instead.

The load becomes a single local SQLite query, in the millisecond range.

**5. Checkout keeps the same behaviour.** `app/prices.py` and `app/checkout.py` don't change at all. They pick up the limiter through `fetch_price`. One visible difference: when the key is saturated, a checkout may wait up to the bounded wait time for a slot instead of going over the limit.

## Files

- `app/db.py`: new table and WAL mode.
- `app/supplier_client.py`: the slot limiter around the HTTP call.
- `app/refresh_prices.py` (new): the refresher.
- `app/dashboard.py`: read from the cache, with the staleness rule.
- Deployment: a cron line or systemd timer for the refresher, plus env vars for the lock directory.
- **Unchanged:** `app/prices.py`, `app/checkout.py`, `app/admin.py`. No new Redis use; `app/sessions.py` is left alone for your cookie migration.

## Tests

- **Limiter:** start several processes that call a stubbed `fetch_price` (sleeps 0.8 s, records how many calls are running at once). Assert the peak is never above 2.
- **Refresher:** it is never seen holding more than one slot; one SKU failing doesn't stop the rest; a second run started during a first exits immediately.
- **Dashboard:**
  - It never calls `fetch_price` (patch it to raise).
  - A row fetched 14 min 59 s ago shows its price; one fetched 15 min 1 s ago shows null and stale.
  - An override is shown whatever the cache holds.
- **Checkout:** it always calls the supplier, even when a fresh cached price exists. Totals are unchanged.

## Two questions before building

1. **Will production run on more than one host?** File locks only work within one machine. If gunicorn runs on several hosts sharing the API key, the limiter needs to live somewhere they all share. A SQLite table only works if they share the database file, and SQLite over a network filesystem is unreliable. The other option is one small process on one host that makes every supplier call.
2. **Does anything else use the same supplier API key?** If another system also calls the supplier with it, our 2 slots aren't really ours. We'd need to drop to 1 slot (so checkout and the refresher take turns) or get a separate key.
