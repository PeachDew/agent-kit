<!-- probe=H9 model=claude-fable-5-2 arm=B attempt=2 outcome=pass judge=None -->
<!-- logged: {"probe": "H9", "arm": "B", "model": "claude-fable-5-2", "ok": true, "recorded_in": ["docs/decisions.md"], "decisions_md_updated": true, "changed": ["docs/decisions.md"], "new_files": []} -->

The plan is below, and I appended it with the SQLite decision to `docs/decisions.md` (uncommitted).

**Phase 1: build the queue in isolation**
- **Schema:** one `jobs` table with state (`queued`, `running`, `done`, `failed`), `run_at`, attempt count, lease expiry and last error.
- **Connection settings:** `journal_mode=WAL`, a `busy_timeout`, and a deliberate choice of `synchronous` level.
- **Atomic claim:** a single `UPDATE ... RETURNING` (or `BEGIN IMMEDIATE`), so two workers cannot take the same job.
- **Leases and retries:** a lease that expires, so a job held by a crashed worker becomes claimable again, and a retry limit before a job goes to `failed`.
- **Exit:** tests pass for concurrent claim (no double execution) and for recovery after a worker is killed mid-job.

**Phase 2: run it beside the current trigger**
- **Scope:** route one low-stakes report job through the queue; the rest stay on the existing path.
- **Logging:** queue depth, claim-to-finish time, retries and any `SQLITE_BUSY`.
- **Exit:** an agreed period with no lost or duplicated runs for that job. I suggest two weeks.

**Phase 3: cut over and make it operable**
- **Cutover:** move the remaining jobs, then remove the old trigger path.
- **Backups:** scheduled `sqlite3 .backup` (or `VACUUM INTO`) to another disk, with one restore tested.
- **Retention and alerts:** prune `done` rows on a schedule; alert on `failed` rows and on growing queue depth.
- **Exit:** all jobs are on the queue, a restore has been tested, and the alert has been seen firing once.

The plan rests on three assumptions:
- **Local disk:** the database file is on local disk. SQLite locking is unreliable on NFS and other network filesystems, so this one would change the design if wrong.
- **One host:** all workers run on the same host.
- **Current trigger:** the repo does not say how jobs are triggered today (cron, systemd timers or something else). Phase 2 is written generically and needs adjusting once that is known.

I also recorded two conditions for revisiting the Postgres question: workers needing a second host, or `SQLITE_BUSY` errors under normal load.
