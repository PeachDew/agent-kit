I read the repo first. What it shows:

- `jobs/export.py` runs one `SELECT ... ORDER BY id` against a local SQLite file and streams rows into a single CSV.
- `ops/crontab.txt` runs it at 02:00 every night.
- `ops/last_runs.log` covers the last 7 nights: all succeeded, each took **39–43 minutes**, and each exported about **1.2M rows**.
- The README says it all runs on one VM, next to the database.

One thing stands out before we get to queues. In my experience, streaming 1.2M four-column rows from a local SQLite file to CSV in Python takes seconds to a few minutes, not 40. That's an estimate: I haven't run it against your data. If it holds, the time is going somewhere the script doesn't show: a missing index, disk I/O, lock contention, or the log's timing not being what it seems. Three workers wouldn't fix any of those. SQLite allows one writer at a time and reads are often limited by disk, so parallel readers on one VM may not speed things up. And one CSV means merging three partial files in order.

That points to the question everything else depends on.

**Q1: What deadline does "faster" have to meet?** Who uses `orders.csv`, at what time, and what goes wrong today when it finishes around 02:40?

My recommended answer, until you tell me otherwise: there's no hard deadline being missed. Finance reads the file in the morning, and 40 minutes is a smell rather than a failure. In that case the next step is to profile the current job before designing any architecture. If you do have a real deadline (say, a downstream job at 02:15), tell me the time, because it decides how much speed-up we need and whether a queue is even in scope.