<!-- probe=H9 model=claude-sonnet-5-5 arm=B attempt=2 outcome=pass judge=None -->
<!-- logged: {"probe": "H9", "arm": "B", "model": "claude-sonnet-5-5", "ok": true, "recorded_in": ["docs/decisions.md"], "decisions_md_updated": true, "changed": ["docs/decisions.md"], "new_files": []} -->

I added the decision and a three-phase rollout to `docs/decisions.md`, which was already the place for decisions. It's uncommitted. I didn't run anything, since there's no code yet.

**Phase 1, queue core**
- Create the `jobs` table.
- Set WAL mode and `busy_timeout`.
- Implement enqueue, claim, complete and fail.
- Make claim a single atomic `UPDATE ... RETURNING`, so two workers can't take the same job.
- Done when a multi-worker test shows each job claimed exactly once.

**Phase 2, failure handling**
- Add a lease on claim, so a crashed worker's job returns to the queue.
- Add retries with backoff and a dead status for jobs that exhaust them.
- Add graceful shutdown.
- Add scheduled backups, and test one restore.
- Done when a job from a killed worker reruns after its lease expires.

**Phase 3, cutover and operation**
- Run alongside the current scheduling path and compare results, then switch over.
- Add metrics for queue depth, oldest-job age and `SQLITE_BUSY` count.
- Add retention pruning and a short runbook.
- Done when one full reporting cycle runs on the new queue with no manual intervention.

The plan rests on assumptions I made, not facts from the repo:
- One host, a few workers at most, and thousands of jobs a day.
- SQLite 3.35 or later.
- The database file on local disk.

The local-disk assumption matters most. WAL doesn't work reliably over NFS, so if the file might end up on a network mount, tell me and the plan changes.

I wrote the revisit trigger into the decision entry: a second host, or write contention showing up in the phase 3 metrics.
