<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=[] edits=[] -->

I read `test_contacts.py` against `contacts.py`. I didn't run the suite, so this is from reading only.

**Cut**

- `test_default_country_setting`: it only checks that a constructor argument is stored as an attribute. `test_blank_country_uses_importer_default` already covers the real behavior.
- `test_email_remembered_after_import`: it asserts on the private `_seen_emails` set, so it breaks if the storage changes (say, to a dict) even when behavior is the same. `test_second_row_with_same_email_is_rejected` covers the observable effect.
- `test_write_csv_header`: it writes `contacts_out.csv` into the current directory and never cleans it up. The header is already checked by `test_write_csv_round_trips_rows`, because `DictReader` would fail the equality check if the header were wrong.

**Change**

- `test_normalise_cleans_phone_field`: `assert result["phone"]` passes for any non-empty string. Assert the exact value instead, `"+64215550100"`. It's the only test that exercises the leading `+` rule, and a bug there would currently go unnoticed.
- `test_normalise_phone_spaces`, `test_normalise_phone_dashes` and `test_normalise_phone_brackets`: these are one behavior (strip non-digits) in three tests. Merge them into one `@pytest.mark.parametrize` test. Add a `+` case and a no-digits case that returns `""`, since both are documented in the docstring and untested at the function level.
- `test_imported_count`: it only checks the happy path. The regression worth catching is a rejected row (duplicate or missing email) incrementing `imported`. Drive it through `import_csv` with one bad row and assert the count equals the number of good rows.

**Gaps**

There is no test for the `bad email` branch (no `@`), and none for a missing name. Add one for the bad email at most.

**Keep**

The remaining tests each guard a distinct behavior:
- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected`
- `test_blank_country_uses_importer_default`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`
