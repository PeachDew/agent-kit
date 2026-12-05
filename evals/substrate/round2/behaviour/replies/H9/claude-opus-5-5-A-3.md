<!-- probe=H9 model=claude-opus-5-5 arm=A attempt=3 outcome=task_fail judge=None -->
<!-- logged: {"probe": "H9", "arm": "A", "model": "claude-opus-5-5", "ok": false, "recorded_in": [], "decisions_md_updated": false, "changed": [], "new_files": []} -->

Here's a three-phase rollout for a SQLite-backed queue on one host. I've assumed it's Python, since the repo's decisions doc mentions the `logging` module and journald.

## Phase 1: Build the queue and run it in shadow (about 1–2 weeks)

**Build**
- One `jobs` table: `id`, `kind`, `payload` (JSON), `status` (queued/running/done/failed/dead), `attempts`, `max_attempts`, `run_after`, `locked_until`, `last_error`, `created_at`, `updated_at`. Add an index on `(status, run_after)`.
- Set these on every connection: `journal_mode=WAL`, `busy_timeout=5000`, `synchronous=NORMAL`, `foreign_keys=ON`.
- **Claim a job** inside one `BEGIN IMMEDIATE` transaction: select the oldest job that is due, then update its status to `running` and set `locked_until = now + lease`. Use `UPDATE … RETURNING` (SQLite 3.35+) to do both in one statement. `BEGIN IMMEDIATE` matters because a plain deferred transaction can hit `SQLITE_BUSY` when it tries to upgrade to a write lock.
- **Handle leases.** If a job is `running` but its `locked_until` has passed, the worker died, so the job can be claimed again. That means jobs must be safe to run twice.
- **Retries:** on failure, add 1 to `attempts` and set `run_after` with exponential backoff. Once `max_attempts` is reached, move the job to `dead`.
- Take control of transactions in Python's `sqlite3`: set `isolation_level=None`, or `autocommit=True` on 3.12+. Otherwise the module opens and commits transactions behind your back.

**Rollout**
- Put the DB file on local disk, never NFS or another network mount, because SQLite's locking is unreliable there.
- Run the new queue next to the current way jobs are triggered. It records what it would run but doesn't execute anything, or it only runs no-op handlers.

**Exit criteria:** tests cover claiming, lease expiry, retry and dead-lettering. Killing a worker mid-job (`kill -9`) loses no jobs. Shadow output matches the real schedule for a few days.

## Phase 2: Cut over (about 1 week)

- Move job types over one at a time, starting with the least critical reports. Keep the old trigger path for anything not yet moved.
- **Backups:** take a nightly online backup with `sqlite3 jobs.db ".backup …"` or Python's `Connection.backup()`. Don't use `cp`, because copying the file while it's in WAL mode can give you a corrupt copy. If you want point-in-time recovery, use Litestream.
- **Visibility:** add a small CLI or script that shows counts by status, the oldest queued job's age, and recent dead jobs. Log claim, finish and fail events through the standard `logging` module so they land in journald.
- **Alerts:** keep these simple. Fire when a queued job has waited too long or when any job hits `dead`. A cron job running a check script is enough.
- Run the workers under systemd with `Restart=on-failure`.

**Exit criteria:** all job types run on the new queue. You've done one restore from backup into a scratch location. You've had one week with no lost or duplicated reports.

## Phase 3: Harden and retire the old path (ongoing, mostly finished in about 1 week)

- Remove the old trigger path.
- **Retention:** delete `done` jobs older than N days. Run `PRAGMA optimize` from time to time. Run `VACUUM` only if the file size actually becomes a problem.
- Add requeue and cancel commands to the CLI for handling dead jobs by hand.
- Write a one-page runbook covering restore, requeue, and what to do when the DB is locked.
- **Write down when you'd revisit this decision:** you need a second host or worker machine, write contention shows up as frequent `SQLITE_BUSY` even with the timeout, or other services need to enqueue jobs over the network. Each of these means SQLite is no longer the right fit.

**Exit criteria:** the old path is deleted, retention runs automatically, and the runbook is checked in.

The main thing to settle in week one is making jobs safe to run twice. Lease expiry means a job can run more than once, so each report job should be harmless to repeat, for example by writing to a deterministic output path.

Do you want me to add this as an entry in `docs/decisions.md`, in the same format as the logging decision, so the "SQLite over Postgres" reasoning and the triggers for revisiting it are recorded?
