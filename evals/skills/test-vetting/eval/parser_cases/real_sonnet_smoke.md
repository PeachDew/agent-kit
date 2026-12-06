I read `test_contacts.py` against `contacts.py` and the test-vetting rubric. I didn't run the suite.

## Cut

- **`test_default_country_setting`**: It only checks that `__init__` stored an attribute, so it restates the implementation. `test_blank_country_uses_importer_default` already covers the behavior that matters.
- **`test_email_remembered_after_import`**: It asserts on the private `_seen_emails`, so it breaks if the dedupe storage changes (say, to a dict). `test_second_row_with_same_email_is_rejected` already checks the public effect.
- **`test_write_csv_header`**: It writes `contacts_out.csv` into the current directory and never cleans it up, so it isn't hermetic and leaves a file behind. It's also redundant. `test_write_csv_round_trips_rows` fails if the header is wrong, because `DictReader` takes its keys from it.

## Change

- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` is a truthy check that passes for almost any output. Use `== "+64215550100"`.
- **`test_normalise_phone_spaces`, `_dashes`, `_brackets`**: These are three copies of one input-to-output table. Merge them into a single `@pytest.mark.parametrize`. Add the two branches nothing tests now: a leading `+` is kept, and input with no digits returns `""`.
- **`test_imported_count`**: It has two Acts, each followed by an assert, so it's two tests sewn together. Rewrite it as one Act: `import_csv` with a good row, a bad row and another good row, then `assert importer.imported == 2`. That also covers the more likely regression, a rejected row being counted.

## Keep as is

- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected`
- `test_blank_country_uses_importer_default`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`

## Gaps

These branches in `contacts.py` have no test:
- the `bad email` error (an email with no `@`)
- a missing name, and the combined `missing name, email` message
- name whitespace collapse (`" ".join(row["name"].split())`)

I'd add these before the suite relies on the `bad email` branch, since it's currently untested. That's my judgment, not something the file proves.
