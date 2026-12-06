This plan doesn't hold up yet. It assumes the export is slow because it runs in one process, and nothing in the repo shows that.

**What the repo shows**
- `jobs/export.py` streams `SELECT id, customer, total, updated_at FROM orders ORDER BY id` from a local sqlite file into a single CSV.
- `ops/last_runs.log`: about 1.2M rows in 39–43 minutes, every night, no failures.
- README: one VM, sqlite on the same machine.

1.2M rows in 40 minutes is about 500 rows/second. A sequential sqlite-to-CSV export of four narrow columns normally runs at tens of thousands of rows per second or more, so I'd expect this job to take under a minute. That figure is my estimate, not a measurement: the database isn't in the repo, so I couldn't time it. Still, the gap is around 100×, which means something specific is slowing it down. Three workers won't fix that. At best they make it three times faster.

**Questions to answer before building**

1. **Where do the 40 minutes go?** Have you profiled it? Time the query alone (`sqlite3 data/orders.db "SELECT count(*) FROM orders"`, then a full `SELECT` sent to `/dev/null`), then the CSV writing alone. Until you know which part is slow, any redesign is a guess.
2. **Is `id` the `INTEGER PRIMARY KEY`?** If it isn't, `ORDER BY id` without an index makes sqlite sort 1.2M rows, possibly in a temp file on disk. Check with `EXPLAIN QUERY PLAN`.
3. **What else touches the database at 02:00?** If the app writes to it while the export runs, sqlite locking (especially without WAL mode) can stall the reader. Three workers would make that contention worse.
4. **What hardware is behind it?** Network storage, a burstable VM that runs out of CPU or I/O credits, or `exports/` on a slow mount would all explain the timing, and all three would slow three workers just as much.
5. **What would three workers split?** Everything runs on one VM, one sqlite file and one disk. If the job is I/O-bound, three readers on the same disk compete for it. If it's CPU-bound, Python's per-row work splits fine across processes, and you still don't need Redis to do that.
6. **Why Redis?** A queue helps when work arrives continuously or comes from many producers. This is one batch job a night with a known size. `multiprocessing` with id-range chunks gives the same parallelism without a new service to install, secure, monitor and keep running. What does Redis give you that a process pool doesn't?
7. **How do the pieces become one CSV?** Finance gets one file. With three workers you need a merge step, ordering by id across chunks, one header row, and a rule for what happens when one worker fails and the other two succeed. Today the job either succeeds or fails as a whole. Can finance cope with a partial file?
8. **Will the data be consistent?** Today one query reads one snapshot. Three workers running separate queries at different moments can each see a different state of `orders` if writes happen during the export. Is that acceptable for finance?
9. **Who needs it faster, and by when?** It starts at 02:00 and finishes around 02:40. If finance reads it at 09:00, the speed doesn't matter to them. What deadline is being missed, or what is the real reason for the change? If the answer is "it will grow", how fast has the row count grown? The last week is flat at about 1.2M.
10. **How will you know it worked?** Set the target as a number, such as "under 5 minutes", and check it against a measured baseline, not against how the design looks.

**My recommendation:** don't build the queue yet. First spend an hour on questions 1–4: time the query, run `EXPLAIN QUERY PLAN`, check the journal mode and what else runs at 02:00. If the cause is an index, a lock or the disk, the fix is probably a few lines and the job drops to minutes. If it turns out the job really is limited by per-row CPU work, a `multiprocessing` version of `export.py` is the next step, still with no Redis.

What do you know about questions 1 and 9? Those two decide whether the rest of the plan matters.