The plan is written and validates (`ok: 4 tasks`). I did not run it, and nothing is committed.

**Files**
- `plans/expense-categories.toml`: four tasks, with `protected = ["tests"]`.
- `tests/acceptance/`: one test file per task, written by me.
- `tests/test_cli.py`: I changed `test_add_and_list` to the new line format. It is protected, so the task agents can't edit it.

**Tasks** (each depends on the one before)

| Task | Outcome | Check runs |
|---|---|---|
| T01 | `Expense.category`: default, validation, `to_dict` and `from_dict` | `test_t01_model` plus the existing model, money, storage and report tests |
| T02 | Storage writes version 2 and reads versions 1 and 2. Any other version raises `ValueError`. | `test_t02_storage` plus the same existing tests |
| T03 | `--category` on `add` and `list`, the new list line format, and invalid categories returning 2 | `test_t03_cli` plus the whole existing suite |
| T04 | `report --by-category`, with `--month` and the `No expenses.` case | `test_t04_report` plus the whole existing suite |

The tests are written to catch likely slips:
- **Category rule:** boundaries at 20 and 21 characters, uppercase, underscore, `é`, a non-ASCII digit, and a trailing newline (which `$` in a regex would let through).
- **Invalid category on `add`/`list`:** `main` must return 2 and not raise `SystemExit` (the T03 task text tells the agent not to use argparse `type=` for this). The file bytes must be unchanged, and `add` must not create the file.
- **Report:** column widths, ties ordered by name, and the plain `report` output staying identical.

**Checks:** I ran each acceptance file against the current code. All four fail because the feature is missing (`unexpected keyword argument 'category'`, `1 != 2` for the version, and the old list line format). The existing non-CLI tests pass, and the only `tests.test_cli` failure is the `test_add_and_list` I updated.

**Assumptions**
- The spec doesn't cover `report --month` without `--by-category`, or `from_dict` on a dict with no `category` key. I left both untested. In T02's scope, `from_dict` may be loosened to default a missing key (version 1 files need that).
- I split the CLI work into T03 and T04 per outcome. The invalid-category cases sit in T03 because they share the same code path.
- A task's check includes the existing suite. A later task that breaks earlier behaviour will fail its own check.

To run it: `python3 .claude/skills/task-plan/scripts/run.py run plans/expense-categories.toml`. Running it starts agents that edit the repo, so say when you want it run.