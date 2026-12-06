Two options. Both come from reading the code: `app/dashboard.py` → `prices.get_price` → `supplier_client.fetch_price`, which makes one HTTP call of about 800 ms per SKU. That works out to roughly 50 products.

One constraint shapes both options. `get_price` is also what `checkout.order_total` uses, and that total is the amount charged to the card. Both plans therefore leave `get_price` and checkout alone and only change the dashboard's path. Both also keep the existing rule that a staff override wins over the supplier price.

**Plan A: fetch prices in parallel (recommended)**
- In `dashboard_rows`, load all overrides with one DB query instead of one query per SKU.
- Fetch supplier prices only for SKUs that have no override, using a bounded thread pool (about 10–16 workers).
- Expected load time: roughly 3–5 s instead of 40 s. Prices stay live and nothing goes stale. There is no new infrastructure and no effect on checkout.
- Risks: it sends bursts of calls to the supplier, which matters if they rate-limit. It also needs a policy for a single failed SKU, such as showing "unavailable" for that row instead of failing the whole page.

**Plan B: cache supplier prices in Redis**
- Add a supplier-price cache with a short TTL, such as 5 minutes, using the Redis instance the sessions already use. A background job or the first request fills it, and the dashboard reads from it.
- Expected load time: under 100 ms once the cache is filled. A cold start is still slow unless something refreshes the cache ahead of time.
- Risks: the dashboard can show prices up to the TTL old, and it adds a refresh job and Redis load. The cache must stay out of `get_price`, or checkout would charge stale prices. It is also the bigger change to build and keep correct.

I recommend A. It solves the problem with a small, local change and doesn't introduce stale prices. If you later need sub-second loads, B can be added on top.

One question that could change the answer: does the supplier API have a bulk-price endpoint? If it does, a single batched call would beat both plans.

Which plan should I write up in full?
