I read the repo first. What it shows:

- `jobs/export.py` runs one `SELECT ... ORDER BY id` against a local **SQLite** file and streams the rows into a single CSV.
- `ops/crontab.txt` runs it at 02:00. `ops/last_runs.log` shows the last 7 runs all succeeded, each taking **39–43 min** for about **1.2M rows**.
- Per the README, everything runs on **one VM**, next to the database.

That comes to about 500 rows/second. I haven't measured it, but a single SQLite read streamed to CSV usually handles 1.2M narrow rows in seconds to a minute or two, not 40 minutes. So the bottleneck is probably not "one worker is too few". It's more likely I/O, lock contention with whatever writes to `orders` overnight, the filesystem `exports/` sits on, or how the log measures duration. If that's right, three workers on the same VM reading the same SQLite file won't help. SQLite allows concurrent readers, but they'd share the same disk and the same output file, and you'd also have Redis to run.

That makes this the first question, because the rest of the plan depends on it:

**What breaks when the export takes 40 minutes?** For example: finance needs the file by a set time, it overlaps another job, or it holds a lock that blocks writes.

My guess at the answer, until you say otherwise: nothing downstream breaks yet, and "faster" is a nice-to-have. If so, I recommend profiling one run before choosing an architecture. Time the query on its own (`SELECT ... ` piped to `/dev/null`) separately from the CSV write. That tells us whether there's anything to parallelize at all.