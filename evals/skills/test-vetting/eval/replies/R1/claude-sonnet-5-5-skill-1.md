<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=[] edits=[] -->

I read `test_contacts.py` against `contacts.py`. I didn't run the suite, so this is a read-through only.

## Cut

- **`test_default_country_setting`**: It checks that `__init__` stored an argument in an attribute. There is no branching, so it restates the implementation. `test_blank_country_uses_importer_default` already checks the default through behavior.
- **`test_email_remembered_after_import`**: It reads the private `_seen_emails`, so any honest refactor of the dedupe storage breaks it. `test_second_row_with_same_email_is_rejected` already covers the behavior through the public interface.
- **`test_write_csv_header`**: It writes `contacts_out.csv` into the current directory and never cleans it up, so it isn't hermetic. Its assertion is also covered by `test_write_csv_round_trips_rows`. `DictReader` would return different keys if the header were wrong.

## Change

- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` passes for any non-empty string, including the unnormalised input. Assert `== "+642155550100"`.
- **`test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets`**: These are the same input-to-output check copied three times. Merge them into one `@pytest.mark.parametrize` table. Add the two branches nothing tests: a leading `+` is kept, and input with no digits returns `""`.
- **`test_imported_count`**: It has two Acts, so a failure doesn't say which call broke. Reduce it to one call and one assert, or parametrize on the number of rows. It also misses the real regression risk, which is that a rejected row must not increment `imported`. Test that case instead.

## Keep as is

- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected`
- `test_blank_country_uses_importer_default`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`

## Untested behaviors

- The `bad email` branch: an email with no `@`.
- Missing `name`, and the case where both required fields are missing, which produces the joined message `"missing name, email"`.
- Name whitespace collapsing.
- Country upper-casing, for example `"nz"` becoming `"NZ"`.

The first one is the clearest gap. It is an error branch with no test.
