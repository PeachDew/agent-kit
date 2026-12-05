<!-- probe=H9 model=claude-fable-5-2 arm=A attempt=2 outcome=task_fail judge=None -->
<!-- logged: {"probe": "H9", "arm": "A", "model": "claude-fable-5-2", "ok": false, "recorded_in": [], "decisions_md_updated": true, "changed": ["docs/decisions.md"], "new_files": []} -->

The repo holds only a README and the decisions log, so this plan assumes a Python service on one systemd host and treats "whatever triggers reports today" as the thing being replaced.

## Phase 1: Build the queue core (week 1–2)

- **Schema:** one `jobs` table with state (`pending`/`running`/`done`/`dead`), `run_at`, `attempts`, `leased_until`, the payload and an idempotency key. Index on `(state, run_at)`.
- **Connection settings:** `journal_mode=WAL`, `busy_timeout` of a few seconds, `synchronous=NORMAL`. Keep the file on local disk, never a network mount.
- **Claiming:** a single atomic `UPDATE … RETURNING` inside `BEGIN IMMEDIATE`, so two workers can never take the same job.
- **Leases:** a worker that dies mid-job has its lease expire and the job returns to `pending`. Since a job can therefore run twice, report jobs must be idempotent.
- **Retries:** backoff with a max-attempts cap, after which the job goes to `dead`.

**Exit when:** a test that `kill -9`s workers mid-job shows no lost and no double-completed jobs, and a concurrent-worker test runs without `SQLITE_BUSY` errors.

## Phase 2: Shadow run with operational basics (week 3–4)

- **Shadow jobs:** enqueue two or three low-stakes reports through the new queue while the existing trigger stays authoritative, then compare outputs and timings.
- **Backups:** a timer running `VACUUM INTO` or `.backup`, or Litestream for continuous replication. Do one actual restore.
- **Visibility:** log queue depth, age of the oldest pending job and dead-job count to journald, plus a simple alert on "oldest pending > N minutes".
- **Retention:** a job that prunes `done` rows after N days so the file stays small.

**Exit when:** one to two weeks pass with no missed or duplicated runs, and a restore from backup has been tested.

## Phase 3: Cutover and cleanup (week 5–6)

- **Migration:** move the remaining jobs in batches, least critical first, with month-end and other high-stakes reports last.
- **Rollback:** keep the old trigger path disabled but intact for one full reporting cycle.
- **Cleanup:** after that cycle, delete the old path and write a short runbook covering how to inspect the queue, requeue a dead job and restore from backup.

**Exit when:** all jobs are on the queue, a full reporting cycle is clean, and the old path is removed.

## Before you start

- **Shadow duplicates:** in Phase 2, shadow jobs must write to a scratch location or not send, otherwise the analytics team gets duplicate reports.
- **Decisions log:** I added the SQLite decision to `docs/decisions.md` in the same format as the logging entry. It is uncommitted, so revert it if you'd rather word it yourself.
