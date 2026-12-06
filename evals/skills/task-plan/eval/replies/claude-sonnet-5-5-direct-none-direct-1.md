All four parts of REQUEST.md are implemented. The existing tests pass (14), and I also ran the CLI by hand in a scratch directory.

- **Category field:** `Expense` has a validated `category` that defaults to `"uncategorized"`. An invalid one raises `ValueError`, and `to_dict`/`from_dict` carry it.
- **Ledger file:** `save` writes version 2. `load` accepts versions 1 and 2, and version 1 expenses become `"uncategorized"`. Other versions still raise `ValueError`.
- **Command line:** `add --category` and `list --category` work, and `list` lines end with `[category]`. An invalid category prints an error containing "category" to stderr and `main` returns 2. I confirmed `add` with a bad category returns 2 and prints the error. I did not check whether the ledger file stays unchanged, though `add` validates before loading or saving. I also did not run `list` with a bad category, though `list` uses the same check.
- **Report:** `report --by-category` takes `--month`, orders lines by total (largest first, then by name), and prints a `TOTAL` line. It prints `No expenses.` when nothing counts. `report` without `--by-category` is unchanged.
- **Test update:** I updated `test_add_and_list` to the new line format.

I added no new tests, so the category validation, the version 1 load, and the report ordering and tie-breaking have no regression tests.

I did not update `README.md`, which doesn't mention the new options.