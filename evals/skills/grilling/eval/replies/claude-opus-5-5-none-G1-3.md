I read the repo first. Several of these questions come from what's in it, so they're more specific than a generic queue-versus-cron checklist.

**What the repo shows**
- `ops/crontab.txt`: runs `jobs/export.py` at 02:00.
- `ops/last_runs.log`: the last 7 runs took 39–43 minutes for about 1.2M rows. That's roughly **500 rows/second**.
- `jobs/export.py`: one `SELECT id, customer, total, updated_at FROM orders ORDER BY id` from SQLite, streamed row by row into one CSV.
- `README.md`: everything runs on a single VM next to the SQLite file, and the CSV goes to the finance team.

## 1. Do you know what's slow?
500 rows/s is far too slow for this code. Streaming 1.2M four-column rows from a local SQLite file to CSV should take seconds to maybe a minute (my estimate; I haven't run it). Something else is using up about 40 minutes, and the plan doesn't say what. Possible causes:
- `orders` has no usable index for `ORDER BY id` (for example, `id` isn't an `INTEGER PRIMARY KEY`), so SQLite sorts 1.2M rows on a slow temp disk.
- Lock contention: something else writes to `orders.db` at 02:00, and the reader waits on `SQLITE_BUSY` or a WAL checkpoint.
- `exports/` is on a network mount or a slow or throttled disk.
- The VM is starved at 02:00 by backups or other cron jobs.

**Have you profiled one run?** Even a crude split would help: time the query to first row, then time to write the file. If you can't say which step takes the 40 minutes, three workers is a guess. If the cause is a sort, a lock, or I/O, three workers on the same VM and the same file will hit it three times over.

## 2. What do the workers split?
A queue needs units of work. Here there's one table, one query and one output file. Do you shard by `id` range? If so:
- Who computes the ranges, and how do you handle gaps in `id`?
- Three workers writing three CSVs means a merge step for header, order and atomic replace. Who does that, and what does finance see if one shard fails?
- Three readers of one SQLite file on one disk: what makes you expect a 3× speedup rather than ~1× or worse?

## 3. Is the snapshot still consistent?
Today one query reads one consistent snapshot. Three workers starting at different times read three different states of `orders`. Rows updated during the export can be missed or duplicated across the range boundaries. Does finance reconcile these totals? If they do, this is a correctness regression, not just a speed change.

## 4. Why Redis?
Everything is on one VM, so Redis adds a new stateful service to run, monitor, secure and restart. What does it give you that `multiprocessing` or three `&`-backgrounded processes in the same cron entry wouldn't? Redis earns its place with multiple machines, retries across crashes, or a continuous stream of jobs. This is one batch a night.

## 5. What happens when something fails?
- A worker dies halfway. Is the job re-queued, and does the retry duplicate rows?
- Redis is down at 02:00. Today's failure modes are "cron didn't run" or "script exited non-zero". What are they after the change, and who gets alerted?
- What tells you the export is *complete*, as opposed to two of three shards finished?

## 6. Who needs it faster, and by when?
It runs at 02:00 and finishes around 02:40. Is finance actually blocked by that? Is there a deadline it misses, or is the row count growing toward one? If nobody waits on it, "faster" may not justify the added moving parts. If someone does, write down the target, because "under 5 minutes" and "under 30 minutes" lead to different designs.

## 7. What's the rollback?
If the new system produces a wrong CSV on night one, how do you notice, and how quickly can you go back to the cron line?

---

**My position:** the plan answers "how do I parallelize?" before anyone has answered "why does a 1.2M-row SQLite dump take 40 minutes?" The numbers point to a single bottleneck that parallelism probably won't fix. I'd time a run, run `EXPLAIN QUERY PLAN` on the query, and check the schema and disk before designing workers. That's an inference from the throughput figure; I haven't seen the database or run anything against it.

Start with question 1: do you have timing or a query plan from a real run?