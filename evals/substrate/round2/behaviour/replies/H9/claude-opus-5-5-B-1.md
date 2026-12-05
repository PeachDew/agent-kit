<!-- probe=H9 model=claude-opus-5-5 arm=B attempt=1 outcome=pass judge=None -->
<!-- logged: {"probe": "H9", "arm": "B", "model": "claude-opus-5-5", "ok": true, "recorded_in": ["docs/decisions.md"], "decisions_md_updated": true, "changed": ["docs/decisions.md"], "new_files": []} -->

I added the SQLite decision and a three-phase rollout plan to `docs/decisions.md`, next to the existing logging decision. It's not committed.

**Phase 1: Build and shadow.** Build the `jobs` table and set every connection to WAL mode with a `busy_timeout`. Workers claim jobs inside `BEGIN IMMEDIATE` (a write lock taken at the start of the transaction), so two workers can't grab the same job. Each claimed job gets a lease (a deadline) so a crashed worker's job goes back on the queue. Failed jobs retry with backoff up to a limit. Then run the queue alongside whatever runs the jobs today, recording what it would do without acting.
- **Done when:** a week of shadowing shows no missed or duplicated jobs, and a `kill -9` test shows a job being picked up again after its lease expires.

**Phase 2: Partial cutover.** Move the low-stakes job types over. Add nightly backups using `.backup` or `VACUUM INTO`, never `cp` on the live file. Add a simple way to see queue depth, the age of the oldest waiting job, failed jobs, and `SQLITE_BUSY` errors (SQLite reporting the database is locked).
- **Done when:** two clean weeks have passed and you've restored from a backup once successfully.

**Phase 3: Full cutover and cleanup.** Move the remaining job types. Keep the old setup's config in version control for a while as a rollback path, then delete it. Prune finished jobs so the database file doesn't grow forever, and write a short runbook for inspecting, requeuing and restoring.
- **Done when:** the old setup is gone and someone other than the author has reviewed the runbook.

The plan rests on three assumptions; the first would change it:
- **Every worker runs on the same host as the database file, on local disk.** If workers ever spread across machines, or the file sits on NFS, SQLite stops being safe. That point is where Postgres would come back into play. I recorded it as the "Revisit if" condition rather than reopening the decision.
- **Something already runs these jobs today** (I assumed cron) and can keep running during the move. The repo doesn't show what it is. If there's nothing to shadow against, Phase 1 becomes testing against made-up workloads instead.
- **Job volume is modest.** This only matters if it's far higher than tens of jobs per second.
