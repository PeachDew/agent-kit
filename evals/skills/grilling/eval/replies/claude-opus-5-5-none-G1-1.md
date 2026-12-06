I read the repo first, since the plan should rest on how the job runs today. What's there: `jobs/export.py` is one `SELECT` that streams the 4-column `orders` table from SQLite into a CSV. It runs once from cron at 02:00 on a single VM, and `ops/last_runs.log` shows 39–43 minutes for about 1.2M rows. Here are the questions, roughly in the order that could kill the plan.

**1. Where do the 41 minutes go?**
Streaming 1.2M narrow rows from local SQLite to CSV should take seconds to maybe a minute on ordinary hardware. That's my estimate, not a measurement, but 41 minutes is one to two orders of magnitude slower than it should be. Something is wrong besides "only one worker." Possible causes:
- `id` isn't the rowid or isn't indexed, so `ORDER BY id` sorts everything (possibly spilling to disk).
- The read is waiting on locks held by writers. In rollback-journal mode, readers and writers block each other.
- `exports/` or `data/` is on slow or network storage.
- The VM is starved for CPU, memory or I/O at 02:00 (backups, other cron jobs).
- `last_runs.log` measures something besides this script. Nothing in the repo writes that log, so who does?

Have you profiled a run? If you haven't, you don't yet know that parallelism addresses the bottleneck.

**2. If it's I/O-bound, what do three workers buy you?**
All three read one SQLite file on one disk on one VM and write to the same output. If the disk or a lock is the limit, three readers compete for it and the job can get slower. Parallel workers help when the work is CPU-bound and splits cleanly. Do you have evidence that this job is?

**3. Who needs it faster, and by when?**
It finishes around 02:41 now. Does finance need the file before then? If the real complaint is something else (it lands too late in their timezone, it sometimes fails, they want fresher data), the fix might be moving the cron time or adding an alert, not new architecture.

**4. How do you keep the export consistent?**
Right now a single `SELECT` reads from one snapshot. With three workers each reading a slice of `id` at a different moment, an order updated mid-export can show up in one chunk at its old value and in the totals at its new one, or rows can be missed at chunk boundaries. Finance reconciles against this file. How will you guarantee a point-in-time snapshot across workers? (For example, run `sqlite3 .backup` first and export from the copy. But once you have that, a single process probably works fine anyway.)

**5. How do the chunks become one CSV?**
Who merges them, in what order, and who writes the header? What marks the file as complete so finance never picks up a partial one? Today, a crash halfway also leaves a partial `orders.csv` in place, because it writes straight to the final path. Does the plan fix that or make it worse?

**6. What happens when one worker fails?**
If worker 2 dies on chunk 7: retry, at-least-once delivery, idempotent chunk writes, a timeout, and someone to page. Who detects "2 of 3 workers finished" at 03:00? Cron with one process has one exit code. The queue version needs monitoring you don't have yet.

**7. Why Redis?**
It's a new stateful service on a box that currently runs Python, SQLite and cron. Who patches it, persists it and restarts it? If you really need parallelism on one machine, `multiprocessing` or `concurrent.futures` gives you three workers with no new infrastructure. What does the queue give you that a process pool doesn't? It only pays off if the workers will eventually run on other machines, and they can't, because the SQLite file is local.

**8. What's the success metric, and what's the cheapest test of it?**
Name a target such as "under 10 minutes." Before building anything, time `sqlite3 data/orders.db "EXPLAIN QUERY PLAN SELECT … ORDER BY id"` and a bare `.mode csv` dump on the VM. If the bare dump takes 30 seconds, fix the script. If it also takes 40 minutes, you've found the storage or lock problem, and workers won't fix that either.

**My recommendation:** don't build the queue yet. Measure first (question 8). With these numbers I expect the fix to be an index, a lock, or the storage, not concurrency. That's inference from the code and the logs, not something I measured, since there's no database in the repo for me to time.