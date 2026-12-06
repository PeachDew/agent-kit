<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=[] edits=[] -->

I read `test_contacts.py` against `contacts.py`. I did not run the suite.

**Cut**

- `test_default_country_setting`: it only checks that a constructor argument is stored on an attribute. It would pass even if the default were never applied. `test_blank_country_uses_importer_default` tests the actual behavior.
- `test_email_remembered_after_import`: it asserts on the private `_seen_emails` set, so it breaks on a harmless refactor such as switching to a dict. `test_second_row_with_same_email_is_rejected` already checks the observable result.
- `test_write_csv_header`: it writes `contacts_out.csv` into the current directory instead of using `tmp_path`, so it leaves a stray file behind. `test_write_csv_round_trips_rows` already covers the header, because `DictReader` takes its keys from it.

**Change**

- `test_normalise_cleans_phone_field`: `assert result["phone"]` passes for any non-empty string, so it would pass on a wrong result. Assert the exact value instead, `"+64215550100"` for that input. That also covers the leading `+`, which no other test covers.
- `test_normalise_phone_spaces`, `test_normalise_phone_dashes` and `test_normalise_phone_brackets`: these are the same test with different input. Merge them into one `@pytest.mark.parametrize` test. Add the two cases that are missing: a leading `+` is kept, and input with no digits returns `""`.
- `test_imported_count`: it only checks the happy path. The regression worth catching is that rejected rows (duplicate, missing or bad email) do not increment `imported`. Add a rejected row to this test, or replace it with one that does.

**Keep as is**

- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected`
- `test_blank_country_uses_importer_default`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`

**Gap**

No test covers the `bad email` branch (an email with no `@`). It is the only `RowError` path with no test, so it is the one test I would add.
