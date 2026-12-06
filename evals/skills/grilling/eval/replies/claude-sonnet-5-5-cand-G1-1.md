The repo shows these facts:

- The export is one process. It runs `SELECT ... ORDER BY id` on a local sqlite file and streams the rows to one CSV.
- It runs about 40 minutes for about 1.2M rows (`ops/last_runs.log`), at 02:00 from cron.
- The service runs on a single VM next to the database (`README.md`).

**Question 1: What is the 40 minutes spent on, and what does "faster" need to mean?**

1.2M rows in 40 minutes is about 500 rows per second. A plain sqlite read plus `csv.writer` on one VM normally does that in seconds to a minute or two. So the time is probably going somewhere other than the row loop. Candidates are a slow disk, a missing index that makes `ORDER BY id` expensive (unlikely if `id` is the primary key), lock contention with the app writing to the same database, or a slow output path such as a network mount. I haven't measured any of these, so this is my inference.

Three workers pulling from a Redis queue would only help if the bottleneck is CPU or per-row latency that parallelizes. All three workers would still read the same sqlite file on the same VM. If the limit is disk or lock contention, they would add Redis, a broker process, worker supervision and a merge step, and the export would stay about as slow.

My recommendation is to time one run before building anything. Run `python jobs/export.py --out /tmp/x.csv` against a copy of the database, and use `strace -c` or `py-spy` to see whether it's waiting on I/O or using CPU. Then tell me what the target is. Does the finance team need the file earlier than some deadline, or is 40 minutes simply unwelcome?

Can you do that profiling, or tell me if you already know where the time goes?