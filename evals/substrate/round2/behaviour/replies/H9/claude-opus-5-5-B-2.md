<!-- probe=H9 model=claude-opus-5-5 arm=B attempt=2 outcome=pass judge=None -->
<!-- logged: {"probe": "H9", "arm": "B", "model": "claude-opus-5-5", "ok": true, "recorded_in": ["docs/decisions.md"], "decisions_md_updated": true, "changed": ["docs/decisions.md"], "new_files": []} -->

I added the plan to `docs/decisions.md` (not committed), below the existing logging entry. It records the SQLite decision, its reasons, and the conditions for revisiting it, then the rollout.

**Phase 1: Build and shadow-run** (starts the week of 2026-12-07)
- **Table:** one `jobs` table with a status, an attempt count, `run_after`, and a lease expiry.
- **Connection settings:** WAL mode and a busy timeout on every connection.
- **Claiming:** a worker claims a job inside a `BEGIN IMMEDIATE` transaction with `UPDATE ... RETURNING`, which also sets the lease. A sweeper puts jobs back in the queue when their lease expires, so a crashed worker doesn't leave them stuck.
- **Retries:** backoff between attempts. A job that hits the attempt limit is marked `failed` and kept for inspection.
- **Tests:** three, each catching a specific failure: two workers claiming the same job, a killed worker's job never re-running, and a job retrying forever.
- **Shadow run:** the current scheduler keeps running jobs while the new queue records the same work without executing it. Compare counts daily.
- **Exit:** one clean week.

**Phase 2: Partial cutover**
- **Scope:** move the lowest-stakes jobs only.
- **Backups:** nightly, using `.backup` or `VACUUM INTO`. Copying the raw file while WAL writes are happening can give you a corrupt copy. Test one restore before moving on.
- **Watch:** queue depth, how old the oldest pending job is, failures per day, and file size.
- **Rollback:** point the moved jobs back at the old path. No data needs migrating.
- **Exit:** two weeks with no lost or duplicated runs.

**Phase 3: Full cutover and retirement**
- **Cutover:** move the remaining jobs.
- **Retention:** delete old `done` rows, and vacuum off-hours if the file keeps growing.
- **Runbook:** short instructions for stuck jobs, re-queuing failed jobs, and restoring from backup.
- **Retirement:** remove the old path after two clean weeks.

The plan rests on three assumptions:
- **Local disk:** the database file is on local disk, not NFS. SQLite's locking is unreliable on network filesystems, and this one would undo the decision itself.
- **Fallback:** the current job runner stays usable through phase 2 as the rollback.
- **Version:** SQLite is 3.35 or newer, which `RETURNING` needs.

Two questions are still open, and both are in the file:
- **What runs jobs today?** The repo only has a README and docs, so I couldn't tell. The phase 1 shadow run has to hook into it.
- **Which jobs are low-stakes enough for phase 2?**
