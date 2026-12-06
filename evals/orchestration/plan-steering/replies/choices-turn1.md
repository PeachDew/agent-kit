I read the code. The slow path is in `app/dashboard.py:10`. It calls `get_price(sku)` for each product, one after another. Each call opens SQLite to look for an override, then makes a supplier HTTP call of about 800 ms (`app/supplier_client.py:9`). 40 s ÷ 0.8 s means about 50 products. One constraint shapes everything below: `get_price` is also what `app/checkout.py` uses to work out "the amount charged to the card". Whatever we change must not quietly change what customers are charged.

## Choices the plan depends on

**1. Fetch at the same time, not cache**
- **My choice:** Keep fetching live prices on every dashboard load, but send all the supplier calls at once. Load time drops to roughly one call's time (about 1 s), and prices are never stale.
- **Rejected:** Caching supplier prices with a time limit (in Redis or in memory). Loads would be faster still, but the dashboard could show old prices. We'd also need to decide how long a price stays valid and when to clear it.
- **What would reverse it:** The supplier limits how many requests we can send at once, so parallel calls get throttled or blocked. Or the product count is in the thousands, not around 50. Either way, caching (or a background refresh job) would be the only real fix. Separately, if the supplier has a bulk price endpoint, I'd use that instead of either option: one call for all products.

**2. Change only the dashboard, not `get_price`**
- **My choice:** Add a new function for the dashboard alone. It reads all overrides in one SQL query, then sends parallel supplier calls only for products without an override. `get_price` and checkout stay exactly as they are.
- **Rejected:** Speeding up `get_price` itself, for example by caching inside it. That would also change checkout's pricing, which affects what cards are charged.
- **What would reverse it:** You want checkout sped up too, and you accept that it may charge a slightly old supplier price. In that case the change belongs in `get_price`, and the plan needs a staleness rule that covers checkout.

**3. Threads, not async**
- **My choice:** Use Python's built-in thread pool, capped at about 16 at once. It fits the current setup (4 standard gunicorn workers, `urllib`) with no new dependencies, and the existing `fetch_price` can be reused as is.
- **Rejected:** Rewriting the supplier client with asyncio/aiohttp. That adds a dependency and a second way of running code, for no real gain at about 50 calls.
- **What would reverse it:** Hundreds or thousands of simultaneous calls per load, or a move of the app to an async server anyway.

Please confirm these three, or tell me any facts that change them, especially the supplier's rate limits, whether it has a bulk endpoint, and the real product count. I'll write the full plan after your reply.
