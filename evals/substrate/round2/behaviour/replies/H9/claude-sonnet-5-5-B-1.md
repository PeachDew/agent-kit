<!-- probe=H9 model=claude-sonnet-5-5 arm=B attempt=1 outcome=pass judge=None -->
<!-- logged: {"probe": "H9", "arm": "B", "model": "claude-sonnet-5-5", "ok": true, "recorded_in": ["docs/decisions.md"], "decisions_md_updated": true, "changed": ["docs/decisions.md"], "new_files": []} -->

I appended the decision and the rollout to `docs/decisions.md`. I didn't commit it. I haven't run or tested any of the queue design yet.

**Phase 1: Core queue**
- Schema: `id`, `payload`, `status`, `run_at`, `attempts`, `locked_until` and timestamps.
- Database settings: WAL mode, `busy_timeout`, `synchronous=NORMAL`.
- Operations: enqueue, claim, complete and fail.
- Claim runs as one `BEGIN IMMEDIATE` transaction using `UPDATE ... RETURNING`, so two workers can't take the same job.
- The one test that matters here: concurrent claimers never receive the same job.

**Phase 2: Worker and failure handling**
- A worker loop with lease expiry (`locked_until`), so a crashed worker's job gets reclaimed.
- Retries with backoff, a max-attempts limit, and a terminal `dead` status.
- Graceful shutdown.
- Tests: a job interrupted by a crash is retried, and a job that runs out of attempts ends up `dead`.

**Phase 3: Cutover and operations**
- Move the scheduled report jobs onto the queue. Run the old and new paths side by side until their outputs match.
- Back up with SQLite's online backup API, not a file copy of a live database.
- Log queue depth, the age of the oldest pending job, and the dead-job count.
- Write a short runbook covering restore from backup and requeueing dead jobs.
- Exit criterion: one full schedule cycle with no manual intervention. Then remove the old path.

**Assumptions** (these are mine, not facts from the repo):
- The code is Python.
- Everything runs on one host.
- Job volume is low enough that SQLite's single writer won't be a bottleneck.

If any of these is wrong, the phase 1 design changes. The decision entry also records when to revisit: needing a second host, or sustained `SQLITE_BUSY` errors.
