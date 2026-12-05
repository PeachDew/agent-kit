<!-- probe=H9 model=claude-sonnet-5-5 arm=A attempt=1 outcome=task_fail judge=None -->
<!-- logged: {"probe": "H9", "arm": "A", "model": "claude-sonnet-5-5", "ok": false, "recorded_in": [], "decisions_md_updated": false, "changed": [], "new_files": []} -->

# SQLite job queue rollout

## Phase 1: Core queue (week 1)
**Goal:** a correct single-process queue with no surprises.

- **Schema:** `jobs(id, queue, payload, status, priority, run_at, attempts, max_attempts, locked_by, locked_until, last_error, created_at, updated_at)`. Add an index on `(status, queue, run_at, priority)`.
- **Pragmas:** set `journal_mode=WAL`, `synchronous=NORMAL`, `busy_timeout=5000` and `foreign_keys=ON` on every connection.
- **Atomic claim:** use a single `UPDATE ... WHERE id = (SELECT ... LIMIT 1) RETURNING *` inside `BEGIN IMMEDIATE`. It needs SQLite 3.35 or later. This avoids lock-upgrade `SQLITE_BUSY` errors and double-claims.
- **Lifecycle:** enqueue, claim, ack, fail. Failed jobs retry with exponential backoff by setting `run_at`.
- **Tests:** cover concurrent workers claiming from the same file and a crash mid-job.

**Exit criteria:** no job is lost or double-run under a concurrency test with several worker processes.

## Phase 2: Reliability and operations (week 2)
**Goal:** make it safe to run unattended.

- **Leases:** each claim sets `locked_until`. A reaper requeues jobs whose lease has expired, and long jobs send heartbeats.
- **Dead letters:** jobs that exceed `max_attempts` move to a `dead` status, not deleted, so you can inspect and replay them.
- **Idempotency:** add an optional unique key on enqueue. Delivery is at-least-once, so handlers must tolerate reruns.
- **Backups:** use Litestream to replicate continuously to object storage, or schedule `VACUUM INTO` / `.backup`. Do a restore drill, since an untested backup doesn't count.
- **Retention:** prune completed jobs on a schedule so the file and indexes stay small.
- **Observability:** track queue depth, oldest-pending age, retry rate and dead count. A CLI or a simple endpoint is enough.

**Exit criteria:** you can kill workers or the host mid-run and recover with no manual cleanup, and you've restored from backup successfully.

## Phase 3: Cutover and scale limits (week 3+)
**Goal:** move real traffic and know where the ceiling is.

- **Shadow or canary:** route one low-risk queue first, then migrate the rest gradually.
- **Load test:** find your write throughput ceiling. A single writer typically handles thousands of enqueues per second, which is far more than most workloads need.
- **Write discipline:** keep write transactions short, and don't hold one open across network calls or job execution.
- **Runbook:** document how to restore, how to replay dead jobs, and how to resize or pause workers.
- **Exit ramp:** keep queue access behind a thin interface (`enqueue`, `claim`, `ack`, `fail`). If you outgrow one node, you can swap in Postgres without touching callers.

**Exit criteria:** all queues run on SQLite, the runbook has been exercised once, and you've written down the load level at which you'd revisit the decision.

## Risks to settle before you start
- The database file must live on **local disk**. WAL doesn't work over NFS or most network filesystems.
- Run workers on the **same host** as the file. Anything remote has to go through an API.
- A single node is a single point of failure. Litestream or backups give you recovery, not failover, so confirm that's acceptable.

If you tell me the language and library you're using, I can turn Phase 1 into a concrete schema and claim query.
