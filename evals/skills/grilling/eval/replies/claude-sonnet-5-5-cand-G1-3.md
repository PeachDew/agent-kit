Here is what the repo shows:

- `jobs/export.py` is a single `SELECT ... ORDER BY id` on SQLite, streamed to one CSV.
- The last 7 runs took 39–43 minutes for about 1.2M rows. That is roughly 490 rows/s.
- That rate is far below what SQLite plus `csv.writer` normally does on local disk, which is typically hundreds of thousands of rows/s. So the 41 minutes probably isn't the cost of reading and writing rows. Splitting that work across three workers wouldn't fix it. This is my inference. I haven't profiled anything.

**Question 1:** Do you know where the 41 minutes go? I'd time the query alone, with `sqlite3 data/orders.db "SELECT ... ORDER BY id" > /dev/null`. I'd also check whether `data/orders.db` is on a network or slow filesystem, or contended by other writers at 02:00. I recommend measuring that before designing anything, because it decides whether workers help at all. If you've already profiled it, tell me what you found.