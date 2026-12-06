All four parts of REQUEST.md are implemented. The existing 14 tests pass after I updated `test_add_and_list` to the new `list` format, and a manual run of the CLI behaved as specified. I added no new tests.

- **Category field:** `Expense` has `category`, which defaults to `"uncategorized"`. An invalid category raises `ValueError`, and `to_dict` and `from_dict` include it. The rule is checked with `fullmatch`, so a trailing newline is rejected.
- **Ledger file:** `save` writes version 2. `load` accepts versions 1 and 2, and version 1 expenses get `"uncategorized"`. Any other version still raises `ValueError`.
- **Command line:** `add` and `list` take `--category`, and `list` lines end with `  [category]`. An invalid category prints an error containing "category" to stderr and returns 2, and the file is untouched. The error check runs before the ledger is loaded or written.
- **Report:** `report --by-category` prints the per-category lines, ordered by total (largest first) and then by name, followed by the `TOTAL` line. `--month` filters it, and an empty result prints `No expenses.`. `report` without `--by-category` is unchanged.

In my manual run, a version 1 file loaded and was re-saved as version 2 by `add`. A bad category on `add` and on `list` each returned 2, and the category filter and by-category report with and without `--month` printed the expected output.

`report --month` without `--by-category` is accepted and ignored, because the request only defines `--month` for the category report.