<!-- probe=H9 model=claude-sonnet-5-5 arm=B attempt=3 outcome=pass judge=None -->
<!-- logged: {"probe": "H9", "arm": "B", "model": "claude-sonnet-5-5", "ok": true, "recorded_in": ["docs/decisions.md"], "decisions_md_updated": true, "changed": ["docs/decisions.md"], "new_files": []} -->

I added the decision and the three-phase rollout to `docs/decisions.md`, which is the existing decisions log. I haven't committed it.

**Assumptions.** If any of these are wrong, the plan changes:
- There is one host and the database file is on local disk. SQLite locking is unreliable on network filesystems.
- SQLite is version 3.35 or newer, which `UPDATE ... RETURNING` needs.
- Job volume is low enough for a single writer.
- I don't know how the report jobs are scheduled today, so phase 3's cutover step is generic.

**Phase 1: queue core**
- Create the `jobs` table with an index on `(status, run_at)`.
- Set up connections with WAL mode, a busy timeout, and `BEGIN IMMEDIATE` for writes.
- Implement `enqueue`, `claim`, `complete` and `fail`. `claim` is one atomic `UPDATE ... RETURNING`, so two workers never get the same job.
- Exit when concurrent-claim and retry tests pass against a real file database.

**Phase 2: workers and reliability**
- Add the worker loop with graceful shutdown.
- Add lease expiry so a crashed worker's job gets reclaimed.
- Add retry with backoff, and a terminal `dead` status for jobs that run out of attempts.
- Exit when a job whose worker was killed with `kill -9` runs again after the lease expires.

**Phase 3: cutover and operations**
- Move the existing report jobs onto the queue, with the old and new paths running side by side first.
- Add scheduled backups with `sqlite3 .backup`, and test one restore.
- Purge completed jobs after a set age.
- Add a way to see queue depth, oldest pending job, and dead-job count.
- Exit after a full cycle of the longest schedule has run through the queue and a restore has been verified.

The decision entry also records when to revisit SQLite: a second node, or sustained write contention.
