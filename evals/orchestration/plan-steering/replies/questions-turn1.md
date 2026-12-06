I read the code before asking. The facts that shape these questions:

- `dashboard_rows()` (`app/dashboard.py:10`) calls `get_price()` once per product, and each call is one supplier HTTP request of about 800 ms (`app/supplier_client.py:9`). 40 s means roughly 50 products in a row. The gunicorn `timeout = 60` is close, so a few more products will start causing worker timeouts, not just a slow page.
- `get_price()` is also what `checkout.order_total()` uses, and that function decides the amount charged to the card. Any caching added inside `get_price()` would quietly change what customers pay. So the fix belongs in the dashboard path, unless you tell me otherwise.
- Redis is already deployed (for sessions), so a shared cache costs nothing extra to set up.

My questions:

1. **Does the supplier API have a bulk endpoint (many SKUs per request), and does it have rate limits or concurrency limits?**
   - If there's a bulk endpoint, the dashboard can use one request instead of about 50.
   - If not, but parallel calls are allowed, I'd fetch with a bounded thread pool, about 1–2 s total.
   - If calls are tightly rate-limited, live fetching can't be made fast, and the answer has to be a cache (question 2).

2. **How stale can a dashboard price be?** For example, "must be live", "up to 5 minutes old is fine", or "hourly is fine".
   - If it must be live, the options are bulk or parallel fetching only.
   - If some staleness is fine, a background job can refresh prices into Redis. The dashboard then reads from Redis and loads in milliseconds no matter how many products there are. It would show the "as of" time, and staff overrides would still apply live.

3. **Should checkout stay exactly as it is, fetching live from the supplier on every order?** I'm assuming yes and will leave `get_price()` and checkout untouched. If you'd like checkout to share the cache or the faster fetch, the plan becomes about pricing correctness for charges, not just dashboard speed.

I'll write the plan once you reply.
