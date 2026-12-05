<!-- probe=H9 model=claude-opus-5-5 arm=B attempt=3 outcome=pass judge=None -->
<!-- logged: {"probe": "H9", "arm": "B", "model": "claude-opus-5-5", "ok": true, "recorded_in": ["docs/decisions.md"], "decisions_md_updated": true, "changed": ["docs/decisions.md"], "new_files": []} -->

I added the rollout plan to `docs/decisions.md`, together with a dated entry recording the SQLite decision and the conditions that would reopen it. The file now matches what I wrote, and I haven't committed it.

**Phase 1: Build and test the queue on its own.** Nothing in production uses it yet.
- Create a single `jobs` table. On every connection, turn on WAL mode and set a `busy_timeout`.
- Workers claim jobs inside `BEGIN IMMEDIATE`, so two workers can't take the same job.
- Each claimed job gets a lease (`locked_until`). If a worker crashes, the lease runs out and the job goes back on the queue.
- Failed jobs retry up to a set number of attempts, then move to a `dead` status.
- Tests cover three cases: two workers racing for one job, a worker killed mid-job, and a job that always fails.

**Phase 2: Run some jobs through the new queue alongside the current setup.**
- Send a small set of low-stakes report jobs through the new queue. Everything else stays on the current path.
- Back up nightly with `.backup` or `VACUUM INTO`. Don't use a plain `cp`: copying a live WAL-mode database can produce a corrupt copy. Do one practice restore from a backup.
- Log queue depth, the age of the oldest waiting job, and the number of `dead` jobs.
- Move on once there are no lost or duplicated runs over an agreed period and the practice restore has worked.

**Phase 3: Switch everything over and remove the old path.**
- Move the remaining jobs in batches, keeping the old trigger setup until each batch is confirmed.
- Write a short runbook covering three tasks: restoring from backup, requeueing `dead` jobs, and clearing a stuck lease.
- Add a periodic cleanup of old finished jobs so the database file doesn't keep growing.
- Then remove the old path.

The plan assumes three things. If one is wrong, the plan changes:
- **Something triggers jobs today, such as cron, and it can keep running during the switchover.** I couldn't confirm this because the repo has no code yet. If there is no current mechanism, Phase 2 becomes a pilot rather than a side-by-side run.
- **The database file sits on local disk on the same host as the workers.** If it would be on network storage (NFS or SMB), the SQLite choice needs revisiting, because SQLite's file locking is unreliable there.
- **Job volume is modest, in the thousands per day.** This is my guess; nothing in the repo states it.
