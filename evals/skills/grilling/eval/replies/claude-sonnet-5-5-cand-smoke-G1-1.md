I read `jobs/export.py`, `ops/crontab.txt`, `ops/last_runs.log` and the README. Two facts from them matter for the plan:

- **The export is one process doing one `SELECT` and one CSV write.** It reads about 1.2M rows from sqlite on a single VM. The 7 logged runs took 39 to 43 minutes, so the time is stable.
- **That rate is about 500 rows/s.** A plain sqlite read plus `csv.writer` loop normally does hundreds of thousands of rows per second on local disk. Nothing in this code explains 40 minutes.

**Question 1: Where do the 40 minutes go?**

A queue with three workers only helps if the time is spent in work that can be split up. If the time goes to something else, adding workers won't speed it up. Possible causes:

- The database file sits on slow or network-mounted storage.
- The export contends with a writer holding a lock on the database.
- The output path is slow.
- Something outside `export.py` is running, such as a wrapper script or a different version of the code on the VM.

Sqlite also allows only one writer at a time, and three workers reading from the same file on the same VM share the same disk. That could limit the gain even if the work can be split.

I recommend profiling one run before choosing a design. Time the `SELECT` iteration separately from the CSV writes, and run `export.py` by hand against a copy of `data/orders.db`. That takes minutes and tells us whether a queue is the right fix.

Do you know where the time goes, or has this never been measured?