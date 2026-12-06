The repo changes what I'd ask. Here's what I read: `jobs/export.py` is one sequential `SELECT ... ORDER BY id` streamed to one CSV. The README says it runs on a single VM next to a sqlite file. The log shows about 1.2M rows in about 41 minutes, which is stable across a week.

**1. Why is it slow? Have you measured?**
- 1.2M rows in 2,460 s is about 490 rows/s. A plain sqlite-to-CSV loop on local disk normally does tens to hundreds of thousands of rows/s, so this is 2 to 3 orders of magnitude slower than expected.
- That suggests the time is going somewhere other than row-by-row Python work. Candidates are:
  - lock contention with a writer
  - a slow or network-mounted disk
  - a cold page cache
  - the `orders` table being huge per row (big blobs)
  - the VM being throttled at 02:00 by other jobs
- Redis workers fix none of these. What evidence do you have that the loop itself is the bottleneck? (This is the one that could kill the plan. Run `time` on the script by hand, plus `EXPLAIN QUERY PLAN` and an I/O check.)

**2. What do the workers parallelize?**
- The runtime is dominated by one reader and one writer. To split the work you need a partitioning scheme, for example `id` ranges.
- Three workers read the same sqlite file on the same VM, so they share the same disk and the same CPU budget. How many cores does the VM have?
- If the bottleneck is disk or the sqlite file, three readers can be slower, not faster.

**3. How is the output reassembled?**
- Today the output is one ordered `orders.csv` (`ORDER BY id`). Does finance depend on that single file and its ordering?
- With three workers you need one of: per-shard files plus a concat step, or a coordinator that waits for all shards and merges them.
- Who runs that step, and what happens if one shard fails? Today a failed run leaves a clear failure. With a queue you can get a partial file that looks complete.

**4. Is the export consistent?**
- A single `SELECT` gives a single snapshot. Three workers started at different moments can see different snapshots, so a row updated between shards can appear in the wrong shard, twice, or not at all.
- Does finance reconcile against totals? If so, you need a shared snapshot, for example a WAL read transaction or a snapshot timestamp using `updated_at`.

**5. What does the new infrastructure cost?**
- This is a single-VM service with no Redis today. You'd be adding Redis (persistence config, memory, monitoring), a worker supervisor (systemd or similar), and retry and idempotency logic.
- What happens when a worker dies mid-shard, or when Redis restarts and loses the queue?
- Is that justified for a job that runs once a night?

**6. What does "faster" mean in numbers?**
- Is the 41 minutes a problem? Nothing in the repo says what the deadline is or when finance reads the file. If the export finishes at 02:41 and nobody looks until morning, speed may not matter.
- What's the target? If it's "under 10 minutes", say so, because that determines which options are viable.

**7. Which cheaper options have you ruled out?**
- Fix whatever question 1 finds.
- Run `sqlite3 -csv` or `.mode csv` directly.
- Use WAL mode and a larger cache.
- Export incrementally by `updated_at` instead of re-exporting 1.2M rows nightly.
- Use a multiprocessing pool inside the single script, with no Redis involved.

**My read (inference, not measured):** the plan has an unexamined assumption in question 1, and a queue isn't a natural fit for a single-VM, once-a-night, single-file job. I'd measure first. Run the script by hand with timing and check where the 41 minutes go. Then decide whether any parallelism is needed. If it is, use `multiprocessing` with shared-snapshot ranges before introducing Redis.

Answer 1, 3 and 6 first. Those three decide whether the rest matters.