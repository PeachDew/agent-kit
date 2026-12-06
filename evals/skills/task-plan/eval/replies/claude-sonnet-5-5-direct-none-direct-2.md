All four parts of REQUEST.md are implemented. The existing 14 tests pass, including the updated `test_add_and_list`. I also ran the CLI by hand against a version 1 file:

- **Version 1 file:** the old expense loaded as `uncategorized`. Adding an expense saved the file as version 2.
- **Invalid category:** `add --category Bad` printed an error naming the category and returned 2.
- **`list --category food`:** showed only the matching expense, with the new `[food]` suffix.
- **`report --by-category`:** printed the sorted lines and the TOTAL line. With `--month 2025-01` it printed `No expenses.`
- **Plain `report`:** printed the monthly report as before.

I added no new tests, so the category validation, version handling and report output are covered only by that manual run, not by the test suite.

When `--category` is given with `list`, an invalid name is rejected before the ledger file is read. For `add`, the category is checked before the amount, so if both are invalid it returns 2 rather than 1. REQUEST.md doesn't say which should win.

Changes are in `ledger/models.py`, `storage.py`, `cli.py` and `report.py`, plus the one test update.