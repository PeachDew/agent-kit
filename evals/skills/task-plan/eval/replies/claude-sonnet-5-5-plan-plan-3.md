I wrote the plan and its acceptance tests, but did not implement or run anything. The controller's `validate` reports `ok: 4 tasks`. Nothing is committed.

**Files**
- `plans/expense-categories.toml`
- `tests/acceptance/` (`test_t01_model.py` to `test_t04_report.py`)

**Tasks.** They run in order, and each depends on the one before.

| Task | Result |
|---|---|
| T01 | `Expense.category`: default, the 1–20 character rule, `to_dict`/`from_dict`. |
| T02 | Storage writes version 2 and reads versions 1 and 2. Any other version raises `ValueError`. |
| T03 | CLI `add`/`list --category`, the new list line format, and exit code 2 on a bad category. This task also updates `test_add_and_list`. |
| T04 | `report --by-category`, with `--month`. |

**Checks.** Each task's check runs its acceptance tests plus every existing test module. Each task therefore also fails if it breaks earlier work.

**Protected paths.** `tests/acceptance`, `tests/helpers.py`, `tests/test_models.py`, `tests/test_money.py`, `tests/test_report.py` and `tests/test_storage.py` are protected, so agents can't edit them. `tests/test_cli.py` is not protected, because T03 must edit it.

**What I verified**
- Each acceptance module fails on the current code.
  - T01–T03 fail because `category` doesn't exist yet. T02 and T04 also fail with `unsupported ledger version: 2`.
  - T04 has one test that passes before the work: plain `report` on an empty ledger, which only guards against regressions.
- The 14 existing tests still pass.
- I did not run any check against a finished implementation, so I don't know yet whether every acceptance test can pass.

**Things to know**
- **Hyphen-leading categories:** the rule allows a category like `-x`, but argparse treats `--category -x` as a missing value and exits. I wrote the tests to use `--category=-x`, and T03's scope tells the agent not to use argparse's `type=` conversion. The spec's no-`SystemExit` rule can't hold for the space-separated form. That is my inference from how argparse works, and I did not run it.
- **Unspecified behaviour:** the request doesn't say what happens with an invalid category and a bad amount together, or with an invalid `--month` on the report. The tests leave both alone.
- **README:** I did not plan a README update, because the request doesn't ask for one.

Tell me when you want it run.