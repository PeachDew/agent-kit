All four parts of REQUEST.md are implemented, and the full suite passes (17 tests, run with `python3 -m unittest`).

- **Category field:** `Expense` has a `category` that defaults to `"uncategorized"`. A category that breaks the rule raises `ValueError`. `to_dict` and `from_dict` include it.
- **Ledger file:** `save` writes version 2. `load` reads versions 1 and 2, giving version 1 expenses `"uncategorized"`. Any other version still raises `ValueError`.
- **Command line:**
  - `add` and `list` take `--category`, and `list` lines end with `  [category]`.
  - An invalid category prints an error containing the word `category` to stderr and `main` returns 2. I checked that the `add` and `list` paths return 2, but not that the ledger file is left unchanged, though the check runs before any load or save.
- **Category report:** `report --by-category` prints the per-category lines and the `TOTAL` line, with `--month` and `No expenses.` handled. Plain `report` is unchanged.

`test_add_and_list` is updated to the new line format. I added three tests: one for `--category` with the category report, one for invalid categories, and one for the version 1 to version 2 upgrade.

`report --month` without `--by-category` is accepted and ignored. The request doesn't say what it should do, so I left it that way.