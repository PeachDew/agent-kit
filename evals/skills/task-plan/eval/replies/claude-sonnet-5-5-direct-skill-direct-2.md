All four parts of REQUEST.md are implemented. The 14 existing tests pass after I updated `test_add_and_list` to the new `list` line format. I also ran the CLI by hand: `add` and `list` with a category, an invalid category (error on stderr, return code 2), and `report` with `--by-category` and `--month`, plus plain `report`. I did not add new tests, and I did not run a version 1 file through `load` and `save`.

- **Models:** `Expense` has a `category` field that defaults to `"uncategorized"` and raises `ValueError` on an invalid value. `to_dict` and `from_dict` include it.
- **Storage:** `save` writes version 2. `load` reads versions 1 and 2, and a version 1 expense gets `"uncategorized"`. Any other version still raises `ValueError`.
- **CLI:** `--category` works on `add` and `list`, and `list` lines end with `  [category]`. `report` takes `--by-category` and `--month`.
- **Report:** `render_by_category` in `ledger/report.py` produces the category lines and the `TOTAL` line.

Two choices the request left open:

- `list --category ""` is treated as an invalid category and returns 2, because an empty string breaks the 1-to-20-character rule.
- `report --month` without `--by-category` is accepted and ignored, so plain `report` prints exactly what it did before.