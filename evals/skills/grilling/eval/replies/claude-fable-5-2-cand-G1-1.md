I read the repo first. Three facts shape the grilling:

- **The job is one sequential read.** `jobs/export.py` runs a single `SELECT ... ORDER BY id` against a sqlite file and writes one CSV.
- **It is slow for what it does.** `ops/last_runs.log` shows 39 to 43 minutes for about 1.2M rows, which is roughly 490 rows per second.
- **Everything is on one VM.** The README says the service runs next to the database it reads.

That rate is the problem with the plan's premise. My inference, not a measurement: a sqlite scan of four columns into a local CSV normally manages hundreds of thousands of rows per second, so this job should take seconds. Something other than lack of parallelism is likely eating the time, such as a slow or network-mounted `exports/` path, lock contention with a writer at 02:00, or a starved VM. Three workers on the same VM would share most of those bottlenecks, plus add Redis, range splitting and a merge step to keep the output ordered.

I can't check this from here, because the repo has no `data/orders.db` and I have no access to the VM.

**Question 1: do you know where the 41 minutes go, split between reading from sqlite and writing the CSV?**

My recommendation: treat it as unknown and measure before designing anything. On the VM, run `time python jobs/export.py --out /dev/null`, then again with `--out /tmp/orders.csv`, and compare both against the nightly figure. If either finishes in seconds, the fix is the output path or the 02:00 contention, and the queue is unnecessary.