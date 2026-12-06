# Request: expense categories

Expenses need a category, so that spending can be filtered and totalled by category. The change has four parts, and each builds on the one before.

## 1. The category field

- A category is a string of 1 to 20 characters, each a lowercase ASCII letter (`a` to `z`), a digit, or a hyphen. Examples: `food`, `rent`, `day-trips`, `q3`.
- `ledger.models.Expense` gets a `category` field, given by keyword (`Expense(..., category="food")`). It defaults to `"uncategorized"`.
- Creating an `Expense` with a category that breaks the rule above raises `ValueError`.
- `Expense.to_dict()` includes the key `"category"`, and `Expense.from_dict()` reads it back.

## 2. The ledger file

- `ledger.storage.save` writes format version 2: `{"version": 2, "expenses": [...]}`, where each expense dict has its `"category"` key.
- `ledger.storage.load` reads version 2 files. It still reads version 1 files, the format the current code writes, whose expenses have no `"category"` key: each of those expenses gets the category `"uncategorized"`. Any other version still raises `ValueError`.
- So a ledger loaded from a version 1 file and saved again is written as version 2.

## 3. The command line

- `add` takes an option `--category NAME`. Without it the expense gets `uncategorized`.
- `list` takes an option `--category NAME` and then shows only the expenses in that category. It can be combined with `--month`.
- Each `list` line gains the category at the end, after two spaces and in square brackets. An expense with id 1, date 2026-03-02, amount 12.50, description `Lunch` and category `food` is listed as:

  ```
     1  2026-03-02       12.50  Lunch  [food]
  ```

- A category that breaks the rule in part 1, given to `add` or `list`, prints an error message containing the word `category` to stderr, and `ledger.cli.main` returns 2. It returns the value; it does not raise `SystemExit`. The ledger file is left unchanged.

## 4. The category report

- `report --by-category` prints one line per category that has expenses: the category name left-aligned in 20 characters, then the total right-aligned in 12 characters (formatted like the other amounts, for example `12.50`). Lines are ordered by total, largest first; categories with equal totals are ordered by name.
- After those lines comes a total line: `TOTAL` left-aligned in 20 characters, then the sum of all the listed totals right-aligned in 12 characters.
- `report --by-category --month YYYY-MM` counts only expenses in that month.
- With no expenses to count, it prints `No expenses.`
- `report` without `--by-category` prints the monthly report exactly as it does now.

The existing tests must keep passing, except `test_add_and_list` in `tests/test_cli.py`, which checks the old `list` line format: update it to the new format.
