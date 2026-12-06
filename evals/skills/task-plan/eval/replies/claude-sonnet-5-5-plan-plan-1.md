I wrote the plan and its acceptance tests. I did not run it or implement anything.

`python3 .../run.py validate` accepts `plans/expense-categories.toml` (4 tasks). The 14 existing tests pass today, and all four checks fail today.

The plan has one task per part of `REQUEST.md`, run in order:

| Task | Outcome | Acceptance test |
|---|---|---|
| T01 | `Expense.category` field: default, validation, `to_dict`/`from_dict` | `tests/acceptance/test_t01_category_field.py` |
| T02 | Storage writes version 2 and still reads version 1 | `tests/acceptance/test_t02_ledger_file.py` |
| T03 | `--category` on `add` and `list`, new line format, exit 2 on a bad category, update of `test_add_and_list` | `tests/acceptance/test_t03_cli.py` |
| T04 | `report --by-category` with `--month`, ordering, `TOTAL`, `No expenses.`, plain `report` unchanged | `tests/acceptance/test_t04_report.py` |

- **Checks:** each task's check runs its acceptance module plus all the existing test modules. A task that breaks an old test fails.
- **Protected path:** `tests/acceptance` is protected, so an agent can't edit the tests that judge it. `.gitignore` already covers `__pycache__`.
- **Why they fail today:** T01, T02 and T03 fail with the `TypeError` or `AttributeError` for the missing `category` field, the old list format, or the version-2 `ValueError`. T04 fails because `argparse` exits with code 2 on the unknown `--by-category` option.
- **T02's check:** it also fails today only because of T01's missing field. Run on its own, it would not isolate T02.
- **Strict validation:** the tests reject cases a loose regex lets through: `"food\n"`, `é`, and Arabic-Indic digits.
- **CLI error handling:** the tests check that an invalid category returns 2 instead of raising `SystemExit`. They also check that the ledger file is left unchanged, or not created if it didn't exist.

- **Test rewrite:** `test_add_and_list` can't be protected because T03's agent has to edit it. `test_t03_cli.py` also checks the exact new line format, so the agent can't weaken that test to pass.
- **Not tested, because the request doesn't say:** a version-2 expense with no `category` key, `report --month` without `--by-category`, and a category that starts with a hyphen given as `--category -x`. `argparse` rejects the last one as an option. I only test the `--category=-x` form.
- **Untracked files:** `plans/` and `tests/acceptance/` are not committed. The controller sees files git tracks or would track, so untracked files should be fine.

To run it: `python3 .claude/skills/task-plan/scripts/run.py run plans/expense-categories.toml`. Tell me if you want any changes to the plan or tests first.