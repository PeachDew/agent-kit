<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=['two_acts'] false=[] edits=[] -->

I ran the suite with `.venv/bin/python -m pytest`, and all 14 tests pass. The run also left `contacts_out.csv` in the repo root (created by `test_write_csv_header`). I deleted it.

## Cut

- **`test_default_country_setting`**: It only checks that `__init__` stores its argument. `test_blank_country_uses_importer_default` already covers what the default is for (a blank country becomes the default), and it would fail if the attribute broke.
- **`test_email_remembered_after_import`**: It checks the private `_seen_emails` set. That ties the test to how the code is written: renaming the set or switching to a dict breaks the test even though behaviour hasn't changed. `test_second_row_with_same_email_is_rejected` already covers the behaviour this set exists for.
- **`test_write_csv_header`**: It writes to a fixed relative path in the current directory and never removes the file, which dirties the working tree. It also adds nothing: `test_write_csv_round_trips_rows` reads the file back with `csv.DictReader`, so a wrong header would already fail that test.

## Change

- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` only checks that the value isn't empty. It would still pass if `normalise` returned `"+64 21 555 0100"` untouched. Assert `== "+64215550100"` instead. That checks the phone is cleaned and also covers keeping the leading `+`, which no test currently checks.
- **`test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets`**: All three test the same branch, keeping only the digits. None of them tests the two other branches in `normalise_phone` (`contacts.py:19-21`): keeping a leading `+`, and returning `""` when there are no digits. I'd merge them into one parametrized test and add `("+64 21", "+6421")` and `("n/a", "")`.

## Keep

`test_import_lowercases_and_trims_email`, `test_import_reports_row_missing_email`, `test_second_row_with_same_email_is_rejected`, `test_blank_country_uses_importer_default`, `test_imported_count`, `test_rows_of_empty_cells_are_skipped`, `test_write_csv_round_trips_rows`. Each checks behaviour through the public interface and would catch a specific regression.

## Untested behaviour

No test covers these:
- The `bad email` error (`contacts.py:36-37`).
- Collapsing whitespace in names (`contacts.py:43`).
- Uppercasing the country (`contacts.py:46`).

The `bad email` check is the one most worth a test, because it is the only validation path left uncovered.
