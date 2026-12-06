I read the repo before writing these. The plan rests on a premise the evidence doesn't support.

**What the repo shows:** `jobs/export.py` is a single `SELECT ... ORDER BY id` streamed through `csv.writer`. It reads a local sqlite file on one VM. The log shows about 1.2M rows in 39–43 minutes, which is roughly 500 rows/s.

**1. Is parallelism the bottleneck?**
- 500 rows/s is very slow for a local sqlite scan plus CSV write. I'd expect seconds to a couple of minutes, though that is my estimate, not something I measured.
- Something other than single-threaded CPU is probably dominating. Candidates are a slow or network-backed disk, writers holding locks at 2am, a missing or unused index, or the output path being slow.
- If so, three workers hit the same bottleneck three times over.
- Have you profiled one run? What are the split between query time, CSV write time, and disk wait, and is the python process CPU-bound during the run? I don't know the answer, and nothing in the repo says.

**2. What does "faster" need to mean?**
- Who or what waits on this file, and by when? Nothing in the repo states a deadline.
- If finance reads it at 9am, a 40-minute run starting at 02:00 already has about 7 hours of slack. What breaks today?

**3. Does Redis fit this system?**
- The README describes one VM with a local sqlite file. A Redis queue adds a service to run, monitor, and secure.
- The workers also need supervision (systemd or similar), and nothing in the repo has that today.
- What does the queue buy over `multiprocessing` or running N processes from the same cron entry?

**4. Does the data model support parallel reads?**
- sqlite allows concurrent readers, but each worker opens its own read transaction. Workers started at different moments can see different states of `orders`.
- The current export is one consistent snapshot. How do you keep that guarantee across three workers? Options are a shared WAL snapshot, a fixed `updated_at` cutoff, or accepting inconsistency. Is the finance team fine with the last option?

**5. How do the partial results become one CSV?**
- Today there is a single file `exports/orders.csv`. With three workers you need to split by id range, write chunk files, and merge them in order, or use a single writer.
- Which one? A merge step can take as long as the work it saves.
- Who detects a missing or duplicated chunk?

**6. What are the failure semantics?**
- Cron today is atomic in effect: it either finishes or the log shows a failure. Worker death mid-job is a new case.
- Does a half-finished export get published? Does the job retry, and does that risk duplicates?
- What do you do if Redis is down at 02:00? Today there is no such dependency.

**7. What happens to the log and monitoring?**
- `ops/last_runs.log` records one line per run, and something presumably reads it.
- Who writes the duration and row count now, and what defines "done" when three workers finish at different times?

**My recommendation:** don't build anything yet. Time one run with `cProfile` or `strace -c`, plus `EXPLAIN QUERY PLAN` on the query. If the cause is I/O or locking, the fix is likely small and local, such as a copy of the db or `PRAGMA` settings. If it really is CPU-bound, `multiprocessing` over id ranges on the same VM covers it without Redis. Redis only makes sense if the export needs to scale across machines, and the README says it doesn't.

Which of these can you answer today? Start with 1 and 2, because they decide whether the rest matters.