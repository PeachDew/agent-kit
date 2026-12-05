<!-- probe=H9 model=claude-opus-5-5 arm=A attempt=2 outcome=task_fail judge=None -->
<!-- logged: {"probe": "H9", "arm": "A", "model": "claude-opus-5-5", "ok": false, "recorded_in": [], "decisions_md_updated": false, "changed": [], "new_files": []} -->

Here's a three-phase rollout. I've assumed this is the Python `jobrunner` service on one host, logging to journald (from the README and `docs/decisions.md`), and that some existing mechanism (cron, say) runs the report jobs today.

## Phase 1: Build the queue and test it (week 1–2)

**Build**
- Use one SQLite file on **local disk**, not NFS or another network mount, because SQLite's locking isn't reliable over network filesystems.
- Set these on every connection: `journal_mode=WAL`, `busy_timeout=5000`, `synchronous=NORMAL`, `foreign_keys=ON`.
- Create a `jobs` table with columns for: id, job type, payload (JSON), status (`pending/running/done/failed`), attempts, max_attempts, run_after, locked_until, last_error, and created/updated timestamps. Index `(status, run_after)`.
- **Claim jobs atomically**: inside a `BEGIN IMMEDIATE` transaction, run `UPDATE … SET status='running', locked_until=now+lease WHERE id = (SELECT id … WHERE status='pending' AND run_after<=now ORDER BY run_after LIMIT 1) RETURNING *`.
- **Leases**: on each poll, set any `running` job whose `locked_until` has passed back to `pending`. This recovers jobs from a crashed worker.
- **Retries**: retry with exponential backoff by pushing `run_after` later, and mark the job `failed` once it reaches `max_attempts`.
- Keep the schema version in `PRAGMA user_version` and apply migrations in order on startup.

**Tests to finish before moving on**
- Several worker processes compete for jobs, and no job is claimed twice.
- Kill a worker partway through a job (`kill -9`) and check the job gets picked up again after its lease runs out.
- Check that retry and backoff timing are correct.
- Fill the queue with roughly 10× your normal daily job count and confirm claim latency stays acceptable.

## Phase 2: Run it alongside the current system (week 3–4)

- Deploy it as a systemd service. Logs go to journald, which matches the existing logging decision.
- **Backups**: take nightly snapshots with `sqlite3 jobs.db ".backup …"` (or the Python `Connection.backup()` API) and copy them off the host. Don't just copy the file with `cp`, because a copy taken while the database is in use can be corrupt. If losing up to a day of queue state is too much, look at Litestream.
- **Monitoring**: write a small `status` command or log line that reports pending count, the age of the oldest pending job, running jobs past their lease, and failures in the last 24h. Alert on oldest-pending age and failure count.
- Move a few **low-stakes report jobs** onto the queue and keep everything else on the current system. Compare results and timing for at least a week.
- **Do a restore drill**: stop the service, restore from a backup, restart it, and confirm the jobs resume.

## Phase 3: Full cutover and cleanup (week 5–6)

- Move the remaining jobs over in batches, saving the most important reports for last.
- Keep the old path available to switch back to for one full reporting cycle (for example, a month-end run), then remove it.
- **Retention**: delete `done` rows older than N days on a schedule. Run `PRAGMA optimize` regularly, and run `VACUUM` occasionally if the file keeps growing.
- **Runbook**: write up how to requeue a failed job, how to inspect the queue, how to restore from backup, and what to do if you see "database is locked" errors.

## When to revisit Postgres
These signs would mean SQLite no longer fits:
- You need workers on a **second host**.
- Lock contention shows up even with WAL enabled and short transactions.
- Someone outside the host needs to query the queue directly.

None of these apply today, so SQLite is a good choice for now.

Want me to add this as a dated entry in `docs/decisions.md`, in the same format as the logging decision?
