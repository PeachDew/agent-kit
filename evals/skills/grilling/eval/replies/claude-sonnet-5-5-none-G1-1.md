I read `jobs/export.py`, `ops/crontab.txt` and `ops/last_runs.log`. The plan has some problems, and I've ranked the questions by how much they matter.

**1. What is slow right now?**
The log shows about 1.2M rows in about 41 minutes, which is roughly 500 rows/s. A single sequential `SELECT ... ORDER BY id` into `csv.writer` on local sqlite usually runs one to two orders of magnitude faster than that. So something other than "one process" is probably the bottleneck. Possible causes:
- Lock contention with the app's writers.
- Slow disk or network storage.
- A missing or unused index.
- The VM being starved at 02:00 by other jobs.

Have you profiled it? If not, run `EXPLAIN QUERY PLAN` and time the query alone against the CSV write. Until you do, I'd call "more workers will make it faster" an unverified assumption. If the cause is contention or I/O, three workers on the same disk could make it slower.

**2. Why Redis?**
Everything runs on one VM, next to the database. A queue exists to distribute work across machines or to decouple producers from consumers. Neither applies here. `multiprocessing.Pool` or three cron-launched processes, each given an id range, would give the same parallelism with no new service to run, monitor, secure or restart. Redis adds a failure mode and nothing else. What does it do for you that a process pool doesn't?

**3. What do the workers split on?**
You need a partitioning scheme such as `id` ranges. That raises further questions:
- Are ids dense and evenly distributed? Gaps would leave some workers with much more to do than others.
- Is the plan to merge the partial CSVs, or to write one file per worker? Finance currently gets a single `exports/orders.csv`. A merge step is serial work, and it adds a new way to fail.

**4. Does the export still have to be consistent?**
Today one connection reads in one implicit snapshot. With three workers on separate connections, each worker sees the table at a different moment. A row updated mid-export could appear stale in one range and fresh in another, so the file would be a mix of states. Does finance need a point-in-time snapshot? If so, you need WAL mode with a coordinated snapshot, or all workers started against a copy of the database.

**5. What does "faster" have to achieve?**
It runs at 02:00 and takes 41 minutes, so it finishes around 02:41. Who is waiting on it, and by when? If finance reads it at 09:00, the export is already fast enough, and this work is cost without benefit. If the real goal is something else, say a fresher export or less load on the database, then the design should target that instead.

**6. What happens when a worker fails?**
Today a failure is a single process exiting non-zero. With a queue you have to answer:
- What happens if one worker dies halfway?
- What happens if Redis restarts and loses the jobs?
- Is a partial file ever visible to finance?
- Does the log line `export ok` still mean the whole export succeeded?

**My recommendation:** don't build it yet. Do question 1 first, which is about 30 minutes of measuring. If the query itself is slow, fixing the query or index may bring the export from 41 minutes to under one. If it really is CPU-bound in the CSV writing, a process pool with id ranges is the most you need. In both cases I don't see a reason for Redis.

Two assumptions I'm making: the log timings reflect the export alone, and the app writes to the database at night. If either is wrong, tell me, because that would change question 1.