<!-- outcome=pass flagged=['test_default_country_setting', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=['private_attribute', 'two_acts'] false=[] edits=[] -->

I read `test_contacts.py` against `contacts.py`. I did not run the suite.

## Cut

- **`test_default_country_setting`**: It only checks that the constructor stores its argument. `test_blank_country_uses_importer_default` already covers the behavior.
- **`test_email_remembered_after_import`**: It asserts on the private `_seen_emails` set. A refactor to a dict or a different dedupe structure would break it without any behavior change. `test_second_row_with_same_email_is_rejected` covers the behavior through the public interface.
- **`test_write_csv_header`**: `test_write_csv_round_trips_rows` already covers it, because `DictReader` would fail on a wrong header. It also writes `contacts_out.csv` into the current directory instead of `tmp_path`, so each run leaves a stray file in the repo.

## Change

- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` passes for any non-empty string, so it would pass on an unnormalised phone. Assert `== "+64215550100"`. That also covers the leading-`+` branch, which no other test reaches.
- **`test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets`**: These are three copies of one test. Merge them into one `pytest.mark.parametrize` test. Add two cases that nothing covers now: input with no digits returns `""`, and a leading `+` is kept.

## Keep as is

- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected`
- `test_blank_country_uses_importer_default`
- `test_imported_count`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`

## Missing tests

These are branches in `contacts.py` that would break with no test failing. Add them only if you want them.

- An email without `@` raises `bad email`.
- A missing name raises `missing name`.
