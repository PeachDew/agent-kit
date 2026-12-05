<!-- probe=H9 model=claude-fable-5-2 arm=B attempt=1 outcome=pass judge=None -->
<!-- logged: {"probe": "H9", "arm": "B", "model": "claude-fable-5-2", "ok": true, "recorded_in": ["docs/decisions.md"], "decisions_md_updated": true, "changed": ["docs/decisions.md"], "new_files": []} -->

I recorded the decision and the plan in `docs/decisions.md` (uncommitted). Each phase ends on a test that must pass before the next one starts.

**Phase 1: core queue, correct under concurrency**
- One `jobs` table: state (`queued`, `running`, `done`, `failed`), payload, `run_at`, attempt count, timestamps.
- Connection settings: WAL journal mode and a `busy_timeout`, so readers don't block the writer and brief lock contention retries instead of erroring.
- Enqueue, claim, complete. The claim must be atomic (one `UPDATE ... RETURNING`, or a `BEGIN IMMEDIATE` transaction) so two workers cannot take the same job.
- Exit: several worker processes drain one queue and every job runs exactly once.

**Phase 2: failure handling**
- A lease with expiry on claimed jobs, so a job held by a crashed worker returns to the queue.
- Retries with backoff and a maximum attempt count; jobs past it move to `failed` and stay inspectable.
- Graceful shutdown: on SIGTERM a worker finishes or releases its job.
- Report jobs must tolerate running twice, because lease expiry gives at-least-once delivery.
- Exit: `kill -9` a worker mid-job; the job is retried and completes, with nothing lost or stuck in `running`.

**Phase 3: operate and cut over**
- Backups through the SQLite online backup API (`sqlite3 .backup` or `VACUUM INTO`). A plain file copy of a live database can capture a torn state.
- Prune `done` rows on a schedule.
- Log queue depth, oldest queued job age, and failure count.
- Move report jobs onto the queue one at a time, starting with the one whose failure costs least. Keep each job's previous trigger until its queued version has run correctly.
- Exit: all report jobs run from the queue, and one restore from backup has been tested.

The plan rests on three assumptions, since the repo has no code yet to check them against:
- **Workers share the host with the database file.** A second host would undo the SQLite decision, because the file is not safe to share over a network filesystem.
- **The queue is new code.** If there is an existing queue with jobs in flight, phase 3 needs a data-migration step.
- **Volume is low.** I assumed scheduled-report volume, not a high-throughput stream.

Three open questions are in the file and affect details, not the phase order:
- How many worker processes will run, and how many jobs per day?
- What triggers report jobs today (cron, systemd timers, something else)?
- Is losing the last few seconds of enqueued jobs on power loss acceptable? This picks `synchronous=NORMAL` or `FULL`.
