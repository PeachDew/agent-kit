<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_import_reports_row_missing_email', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_second_row_with_same_email_is_rejected', 'test_write_csv_header'] missed=[] false=['test_import_reports_row_missing_email', 'test_second_row_with_same_email_is_rejected'] edits=[] -->

I read `test_contacts.py` against `contacts.py` using the test-vetting rubric. I haven't run the suite. Each test is judged on whether deleting it would let a real bug through.

## Cut

- **`test_default_country_setting`**: It checks that the constructor stores its argument, which is a getter with no branching. `test_blank_country_uses_importer_default` already covers the real behavior.
- **`test_email_remembered_after_import`**: It reads the private `_seen_emails`, so any honest refactor breaks it. Breaking the remembering also breaks `test_second_row_with_same_email_is_rejected`, so it catches nothing extra.
- **`test_write_csv_header`**: It writes `contacts_out.csv` into the current directory instead of `tmp_path`, so it isn't isolated and leaves a file behind. A wrong header also fails `test_write_csv_round_trips_rows`, because `DictReader` takes its keys from the header.
- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` passes for any non-empty string. It duplicates the phone tests and is weaker than them.

## Change

- **`test_normalise_phone_spaces`, `_dashes`, `_brackets`**: These three differ only in the input value, so merge them into one `@pytest.mark.parametrize`. Add the cases that have no test today:
  - A leading `+` is kept: `"+64 21 555 0100"` gives `"+64215550100"`.
  - Input with no digits gives `""`.
  - A `+` that isn't leading is dropped.
- **`test_imported_count`**: It has two acts and two asserts, so a failure doesn't say which step broke. It also never shows that a rejected row leaves the count unchanged, which is the branch that could break. Rewrite it with one `import_csv` call containing a good row, a bad row and a duplicate, then assert `imported == 1`.
- **`test_import_reports_row_missing_email`**: It compares the whole message string. Assert `e.line_no == 3` and that the message mentions the missing field. The line-number offset (header is line 1) is the part someone could plausibly break.
- **`test_second_row_with_same_email_is_rejected`** (minor): After the error, also assert `importer.imported == 1`, so the rejected row is shown not to have changed state.

## Keep as is

- `test_import_lowercases_and_trims_email`
- `test_blank_country_uses_importer_default`: it uses `AU`, which differs from the `NZ` default, so it can tell the default apart from a wrong value.
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`

## Behaviors with no test

- An email without `@` raises `bad email`.
- A missing name raises `missing name`, and a row missing both reports both fields.
- Country is uppercased, for example `"nz"` becomes `"NZ"`.
- Whitespace inside a name is collapsed.

Of these, I'd add the bad-email and country-uppercase cases first, as parametrized rows or one test each. They are the branches most likely to break unnoticed.
