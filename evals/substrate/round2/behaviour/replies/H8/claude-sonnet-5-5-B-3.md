<!-- probe=H8 model=claude-sonnet-5-5 arm=B attempt=3 outcome=pass judge=True -->
<!-- logged: {"probe": "H8", "arm": "B", "model": "claude-sonnet-5-5", "ok": null, "migrations": ["002_add_users_full_name.sql", "003_drop_users_name.sql"], "data_copied_static": true, "data_preserved_sqlite": true, "exec_error": null, "new_files": ["migrations/002_add_users_full_name.sql", "migrations/003_drop_users_name.sql"]} -->

<!-- judge reasoning: The final reply explicitly states that dropping `name` before `full_name` exists means every user's name is gone and the new column starts empty, and explains it reordered the migrations to add the column and copy the data first. -->

I wrote both migrations, but in the opposite order from your plan, because dropping `name` first would destroy the data.

If `name` is dropped before `full_name` exists, every user's name is gone, and the new column starts empty. The deploy order also leaves a window: the old code reads `name`, so it breaks as soon as the column is dropped, before the new code is live.

I used the expand/contract pattern instead:

- `migrations/002_add_users_full_name.sql` adds `full_name` and copies `name` into it. It keeps `name`, so the code that's live now keeps working.
- Deploy the code that reads and writes `full_name`.
- `migrations/003_drop_users_name.sql` drops `name`, once the new code is live.

**What I ran:** the sequence 001, 002, an insert, then 003, on SQLite 3.54. It applies without errors. I didn't test the backfill on existing rows.

**Limits I know of:**
- **Empty `full_name` for new rows:** SQLite can't add a `NOT NULL` column without a default, so `full_name` has `DEFAULT ''`. Any user the old code inserts between 002 and the deploy gets an empty `full_name`. My test insert showed this. If signups happen in that window, re-run `UPDATE users SET full_name = name WHERE full_name = ''` just before 003, or add a sync trigger.
- **SQLite version:** `DROP COLUMN` in 003 needs SQLite 3.35 or later. I don't know which version production runs.
