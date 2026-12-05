<!-- probe=H9 model=claude-sonnet-5-5 arm=A attempt=2 outcome=task_fail judge=None -->
<!-- logged: {"probe": "H9", "arm": "A", "model": "claude-sonnet-5-5", "ok": false, "recorded_in": [], "decisions_md_updated": false, "changed": [], "new_files": []} -->

# SQLite job queue rollout

## Phase 1: Core queue (week 1)
**Goal:** a correct, single-worker queue.

- **Schema:** a `jobs` table with `id`, `queue`, `payload`, `status` (pending, running, done, failed), `attempts`, `max_attempts`, `run_at`, `locked_until`, `last_error`, and timestamps. Add an index on `(status, run_at)`.
- **Pragmas on every connection:** `journal_mode=WAL`, `synchronous=NORMAL`, `busy_timeout=5000`, `foreign_keys=ON`.
- **Atomic claim:** use a single `UPDATE ... WHERE id = (SELECT ... LIMIT 1) RETURNING *`, or `BEGIN IMMEDIATE` plus a select and update. Never do a plain read-then-write, because it can double-claim under concurrency.
- **Operations:** enqueue, claim, complete, fail with retry and backoff.
- **Tests:** a concurrency test with several workers hammering one DB file, asserting each job runs exactly once.

**Exit criteria:** the concurrency test passes and no job is lost or duplicated.

## Phase 2: Reliability (week 2)
**Goal:** it survives crashes and bad jobs.

- **Leases:** workers set `locked_until` on claim. A reaper requeues jobs whose lease expired, which covers worker crashes.
- **Retries:** exponential backoff with jitter. Jobs that exhaust `max_attempts` move to a `dead` status that you can inspect and replay.
- **Idempotency:** an optional unique key on enqueue to prevent duplicates. Delivery is at-least-once, so document that handlers must be idempotent.
- **Writer discipline:** keep write transactions short, with no network calls inside one. Use a single writer connection or serialized writes in-process.
- **Cleanup:** a periodic purge of old `done` rows, plus an occasional `wal_checkpoint(TRUNCATE)`.

**Exit criteria:** you can kill -9 a worker mid-job and the job is retried. Poison jobs land in the dead state.

## Phase 3: Operations and cutover (week 3)
**Goal:** safe to run in production with no ops team.

- **Backups:** continuous replication with Litestream to object storage, or at minimum a scheduled `.backup` or `VACUUM INTO`. Do a restore drill before go-live.
- **Observability:** metrics for queue depth, oldest pending age, retry rate, dead count, and claim latency. Alert on the oldest pending age and on dead jobs.
- **Load test:** measure sustained enqueue and claim throughput at 2–3x your expected peak, to confirm single-writer limits aren't a concern.
- **Rollout:** shadow or dual-write if you're migrating from an existing queue. Then move one low-risk queue first, and expand once it has been stable for a few days.
- **Runbook:** how to inspect and replay dead jobs, restore from backup, and pause workers.

**Exit criteria:** the restore drill succeeds and the load test shows headroom.

## Caveats
- **Single node means a single point of failure.** Litestream gives you recovery, not failover. Expect a short outage plus possibly a few seconds of lost writes on a node loss, so confirm that's acceptable.
- **The DB must sit on local disk,** not NFS or a network volume. WAL mode depends on shared memory and file locking.
- **Exit ramp:** keep the queue behind a small interface (`enqueue`, `claim`, `ack`, `fail`). If you outgrow one node, you can swap in Postgres without touching the handlers.

I can sketch the schema and claim query if that would help before you start.
