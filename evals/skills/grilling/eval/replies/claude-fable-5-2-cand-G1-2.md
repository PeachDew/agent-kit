I read the repo first. Three facts shape the questions:

- **The export is a single sequential read.** `jobs/export.py` runs one `SELECT ... ORDER BY id` against a sqlite file and writes one CSV. Nothing in it is a unit of work that a queue could hand out.
- **The throughput is suspiciously low.** `ops/last_runs.log` shows about 1.2M rows in 39 to 43 minutes, roughly 490 rows/s. A plain sqlite-to-CSV loop in Python normally does hundreds of thousands of rows per second, so this job should take seconds. Something other than lack of parallelism is eating the time: my guesses are lock contention with a writer, slow disk, or `orders` being a view or lacking an index on `id`. I could not check which, because the database is not in the repo.
- **Everything is on one VM** (README). Three workers would share the same disk and the same sqlite file, so if the bottleneck is I/O or locking, they would split the same 41 minutes between them or make it worse.

My inference is that the plan treats a symptom, and that finding the cause of the 490 rows/s will likely be a far smaller change than Redis plus workers. That needs a measurement to confirm.

**Question 1: what concretely goes wrong when the export finishes at 02:41 instead of, say, 02:05?**

Examples would be finance needing the file by a deadline, the run colliding with another job, or it holding a lock that blocks writes.

My recommended answer: if you can't name a consumer or a deadline, don't build anything. If you can, that gives us a target duration, and the next step is timing the query on the VM, not designing the queue.