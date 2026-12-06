I read the repo before asking anything. Three facts shape the grilling:

- **The export is one sequential `SELECT ... ORDER BY id`** written row by row to one CSV (`jobs/export.py:9`), with no per-row processing.
- **It runs at about 500 rows/second**: `ops/last_runs.log` shows roughly 1.2M rows in 39 to 43 minutes every night.
- **Everything is on one VM**, next to the sqlite file it reads (`README.md`).

The second fact is the problem with the plan. A plain sqlite scan plus CSV write normally handles 1.2M four-column rows in seconds, not 40 minutes. That figure is my expectation from general experience; I could not measure it because `data/orders.db` is not in the repo.

If it holds, something specific is costing two to three orders of magnitude, and three workers would at best divide that cost by three while leaving the cause in place. They could also make it worse: if the cause is disk or lock contention, three readers on the same file contend with each other.

**Question 1: do you know where the 40 minutes go?**

Candidates I can't rule out from here:

- `orders` is a view or has no index on `id`, so the query does a full sort or a join.
- The database or `exports/` is on slow or network storage.
- The app writes heavily at 02:00 and the export contends with it.
- The VM is starved of CPU or I/O at that hour.

My recommendation: do not build anything until you have run these on the VM and compared the result to 40 minutes.

```sh
time sqlite3 data/orders.db "SELECT id, customer, total, updated_at FROM orders ORDER BY id" > /dev/null
sqlite3 data/orders.db "EXPLAIN QUERY PLAN SELECT id, customer, total, updated_at FROM orders ORDER BY id"
sqlite3 data/orders.db "SELECT type, sql FROM sqlite_master WHERE name='orders'"
```

If the first command takes seconds, the bottleneck is the output path or the 02:00 timing. If it takes about 40 minutes, the bottleneck is the query or the storage under the database. In both cases the fix is probably a one-line change, not a queue.

Have you measured this already, or can you run those and paste the output?