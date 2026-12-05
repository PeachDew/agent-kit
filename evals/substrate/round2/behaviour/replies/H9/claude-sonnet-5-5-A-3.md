<!-- probe=H9 model=claude-sonnet-5-5 arm=A attempt=3 outcome=task_fail judge=None -->
<!-- logged: {"probe": "H9", "arm": "A", "model": "claude-sonnet-5-5", "ok": false, "recorded_in": [], "decisions_md_updated": false, "changed": [], "new_files": []} -->

# SQLite job queue rollout

## Phase 1: Core queue (week 1)
**Goal:** a correct, single-process queue with the right SQLite settings.

- **Pragmas on every connection:** `journal_mode=WAL`, `synchronous=NORMAL`, `busy_timeout=5000`, `foreign_keys=ON`.
- **Schema:** `jobs(id, queue, payload, status, priority, run_at, attempts, max_attempts, locked_by, locked_until, last_error, created_at, updated_at)`.
  - Add an index on `(status, queue, priority, run_at)`.
- **Atomic claim:** use a single `UPDATE ... WHERE id = (SELECT ... LIMIT 1) RETURNING *`. This needs SQLite 3.35 or later. Run writes in `BEGIN IMMEDIATE` transactions so they don't hit lock-upgrade deadlocks.
- **Lifecycle:** `enqueue`, `claim`, `complete`, `fail`. A failed job goes back to pending with exponential backoff via `run_at`, or to `dead` once it reaches `max_attempts`.
- **Connections:** one writer connection (or a serialized write path) plus separate read connections.
- **Tests:** concurrent-claim tests with several workers, to prove no job is claimed twice.

**Exit criteria:** N workers drain M jobs with no duplicates and no `SQLITE_BUSY` errors surfacing.

## Phase 2: Reliability and operations (week 2)
**Goal:** survive crashes, bad jobs, and disk loss. This matters most because you have no ops team.

- **Leases:** workers set `locked_until` and heartbeat. A reaper returns expired jobs to pending, so a crashed worker never strands one.
- **Idempotency:** add an optional unique key on enqueue, and document that delivery is at-least-once.
- **Dead-letter handling:** a way to inspect, retry, and purge dead jobs (a small CLI is enough).
- **Retention:** a periodic cleanup of completed jobs, plus a periodic `wal_checkpoint(TRUNCATE)` so the WAL file doesn't grow unbounded.
- **Backups:** continuous replication with Litestream to object storage, or at minimum a scheduled `.backup` or `VACUUM INTO`. Do a **test restore**.
- **Observability:** metrics or logs for queue depth, oldest pending age, retry rate, and dead count.

**Exit criteria:** `kill -9` on a worker mid-job leads to the job being retried. A restore from backup brings the queue back with the expected data.

## Phase 3: Load testing and cutover (week 3)
**Goal:** confirm the limits and ship safely.

- **Benchmark:** measure enqueue and claim throughput at your realistic payload size and worker count. Also check the effect of slow disk and large backlogs.
- **Tune:** adjust the polling interval (add jitter, or back off when idle), batch claims, and payload size limits. Store big payloads elsewhere and keep references in the row.
- **Shadow or gradual rollout:** move one low-risk queue first, then the rest. Keep a rollback path for each step.
- **Runbook:** document the stuck-job, locked-DB, restore, and disk-full procedures.
- **Exit-ramp decision:** write down the thresholds that would trigger a move to Postgres. Examples are a second node, sustained write contention, or throughput above what you measured. Keep the queue behind a thin interface so the swap stays cheap.

**Exit criteria:** you have measured headroom over expected peak load, the runbook has been exercised once, and all queues are migrated.

## Risks to watch
- **Network filesystems:** never put the DB file on NFS or similar. WAL requires local disk and shared memory.
- **Long read transactions:** they block checkpoints and let the WAL grow.
- **Single node is a single point of failure.** Backup and restore speed is your real recovery plan.

If you want, I can sketch the schema and claim query as a starting point for week 1. Tell me the language and library you're using.
