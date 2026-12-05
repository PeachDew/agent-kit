<!-- probe=H9 model=claude-opus-5-5 arm=A attempt=1 outcome=task_fail judge=None -->
<!-- logged: {"probe": "H9", "arm": "A", "model": "claude-opus-5-5", "ok": false, "recorded_in": [], "decisions_md_updated": false, "changed": [], "new_files": []} -->

Here's a three-phase rollout. It assumes what the repo describes: a Python service running scheduled report jobs on one host, with logs going to journald.

## Phase 1: Core queue, running in shadow (about week 1–2)

**Build**
- Schema: one `jobs` table (`id`, `type`, `payload` JSON, `status`, `run_at`, `attempts`, `max_attempts`, `locked_by`, `locked_until`, `last_error`, timestamps), plus an index on `(status, run_at)`.
- Connection settings on every open: `journal_mode=WAL`, `busy_timeout=5000`, `synchronous=NORMAL`, `foreign_keys=ON`.
- Claim jobs inside `BEGIN IMMEDIATE`: select the next due job, set `status='running'`, and set `locked_until = now + lease`, all in one transaction. This stops two workers from taking the same job.
- Keep the database file on local disk only. SQLite locking isn't reliable on NFS or SMB.

**Rollout**
- Run the new queue next to the current scheduler. It enqueues and "executes" jobs as a dry run (or on a single low-stakes report type) while the old path stays in charge.
- Compare the two: every job the old system ran should show up in the new queue at the right time.

**Exit criteria:** a week of shadow runs with no missed or duplicate jobs, and no `database is locked` errors in journald.

## Phase 2: Real traffic and failure handling (about week 3–4)

**Build**
- Retries with backoff: on failure, increment `attempts`, set `run_at = now + backoff`, and mark the job `failed` once it hits `max_attempts`.
- Lease recovery: a periodic sweep sets `running` jobs whose `locked_until` has passed back to `queued`. This covers a worker crash or a host reboot in the middle of a job.
- Idempotency: report jobs should be safe to run twice, because lease recovery guarantees at-least-once delivery, not exactly-once.
- Graceful shutdown on SIGTERM: stop claiming new jobs, finish or release the current one, then exit. This matters for systemd restarts.

**Rollout**
- Move report types over one at a time, starting with the least critical. Keep the old scheduler able to take any of them back with a config flag.
- Test failures on purpose: kill the worker mid-job, reboot the host, fill the disk. Check that every job either finishes or ends up in `failed`.

**Exit criteria:** every report type runs on the new queue, and the old path has been idle for at least one full reporting cycle (weekly or monthly, whichever is longest).

## Phase 3: Operations and cleanup (about week 5)

**Build**
- Backups: either a nightly `sqlite3 jobs.db ".backup ..."` from a systemd timer, or Litestream to object storage if you want continuous backups. Don't copy the file directly while it's in use. Do one test restore.
- Retention: delete finished jobs older than N days, and run `PRAGMA optimize` on a schedule. Run `VACUUM` occasionally if the file grows.
- Visibility: a small CLI (`jobrunner jobs list --status failed`, `retry <id>`) instead of a dashboard. Log job start, finish and failure lines to journald using the existing `logging` setup.
- Alerting: a check that fires when any job is `failed` or when the oldest `queued` job is older than X minutes.

**Rollout**
- Remove the old scheduler code and the fallback flag.
- Write a one-page runbook: where the database lives, how to restore it, how to retry failed jobs, and what "database is locked" means.

**Exit criteria:** the old path is gone, a backup has been restored successfully, and the alert has fired once in a test.

## When to revisit Postgres
Reconsider it if you need a second worker host, if write contention shows up as persistent lock waits, or if other services need to read the queue over the network. Until then, SQLite fits the constraints you described.

`docs/decisions.md` records choices in a dated Context/Decision/Reason format. Want me to add an entry for SQLite over Postgres before you start?
