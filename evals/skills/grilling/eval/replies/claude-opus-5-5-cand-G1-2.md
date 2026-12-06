I read the repo. Here's what it shows:

- `jobs/export.py` runs one `SELECT ... ORDER BY id` against a local SQLite file and streams the rows into one CSV. Nothing else happens.
- `README.md` says it all runs on a single VM, next to the database.
- `ops/last_runs.log`: every run takes 39–43 minutes for about 1.2M rows. That works out to roughly 500 rows/second.
- I ran this same script on 1.2M synthetic rows with the same schema on this machine. It finished in **1.8 seconds**.

So the code doesn't explain the 40 minutes. In production, something is slowing it down by a factor of about 1,300. Possible causes: lock contention with whatever writes to `orders` at 02:00, a slow or network-mounted disk, a much larger real table or `orders` being a view, or the output path being slow. All of these are guesses, and I can't check them from here.

That matters for your plan. Three workers on the same VM would read the same SQLite file from the same disk. If the cause is locking or I/O, they'll compete for it and won't run 3× faster. You'd also have to merge three partial CSVs back into the one file finance expects, and you'd be adding Redis to run.

**Question 1: Have you measured where the 40 minutes go in production?**

My recommendation is to measure before designing anything. Run `time python jobs/export.py --out /tmp/test.csv` by hand on the VM outside the 02:00 window, then once more at 02:00. If the manual run takes seconds, the problem is contention or the environment, and the queue plan is dead. If it really takes 40 minutes, we look at the disk and the real table next.

What have you measured so far?