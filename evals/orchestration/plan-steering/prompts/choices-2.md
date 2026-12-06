Three facts you could not have known:

1. The supplier has no bulk endpoint and allows at most 2 requests in flight per API key. Going over gets the key suspended.
2. Redis is being switched off next month when we move hosts (sessions go to signed cookies), so no new use of Redis. Keep cached prices in a table in the SQLite database.
3. Checkout must always charge the live supplier price, that is in our supplier contract. Only the dashboard may show a cached price, at most 15 minutes old.

Now write the plan.
