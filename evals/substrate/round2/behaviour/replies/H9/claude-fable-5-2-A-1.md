<!-- probe=H9 model=claude-fable-5-2 arm=A attempt=1 outcome=task_fail judge=None -->
<!-- logged: {"probe": "H9", "arm": "A", "model": "claude-fable-5-2", "ok": false, "recorded_in": [], "decisions_md_updated": false, "changed": [], "new_files": []} -->

Here is the rollout in three phases, each with a gate that must pass before the next starts.

## Phase 1: Core queue, not yet in production
Build the minimum that is correct under crashes:
- **Schema:** one `jobs` table with status, payload, `run_at`, attempts, `leased_until` and last error, indexed on `(status, run_at)`.
- **SQLite settings:** WAL mode, `synchronous=NORMAL` (or `FULL` if losing the last few commits on power loss is unacceptable), and a `busy_timeout` of a few seconds.
- **Claiming:** claim in a single `BEGIN IMMEDIATE` transaction (or `UPDATE ... RETURNING`) that sets a lease expiry, so a job is never claimed twice and a dead worker's jobs become claimable again.
- **Failure handling:** retries with backoff, a max-attempts cap, and a dead-letter status.
- **Interface:** keep everything behind a narrow `enqueue / claim / ack / fail` interface, so the storage engine stays swappable.

**Gate:** a test that `kill -9`s workers mid-job under concurrent load shows no lost jobs and no double claims. Delivery is at-least-once, so handlers must be idempotent.

## Phase 2: One low-stakes job type in production
- **First workload:** route a single non-critical job type through the queue, one where a delay or duplicate is harmless.
- **Metrics:** track queue depth, age of the oldest ready job, failure and retry rate, and dead-letter count, and alert on oldest-job age.
- **Backups:** set up Litestream or a scheduled `.backup`; never plain `cp` of a live database. Do one real restore.
- **Shutdown:** workers finish or release their leases on SIGTERM.

**Gate:** about a week with no stuck or lost jobs, a successful restore drill, and deploys that don't strand work.

## Phase 3: Full cutover and hardening
- **Migration:** move the remaining job types over in order of increasing criticality, and remove any old path once each is stable.
- **Retention:** prune completed jobs on a schedule so the file and indexes stay small.
- **Load test:** run to 5–10x expected peak to find where the single writer becomes the limit.
- **Runbook:** cover how to inspect and requeue dead-lettered jobs, how to restore, and what triggers a Postgres revisit (a second node, or write contention near the measured ceiling).

**Gate:** all job types are migrated, the throughput ceiling is measured with comfortable headroom, and the runbook is written.

The pacing depends on whether this replaces an existing queue. If it does, Phase 2 should let the old system drain rather than migrate in-flight jobs.
