<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=[] edits=[] -->

I read `test_contacts.py` against `contacts.py` but did not run the suite. Two tests should be cut and three changed. The other nine are sound.

## Cut

- **`test_default_country_setting`**: it only checks that a constructor argument is stored on the attribute. No branching is involved. `test_blank_country_uses_importer_default` already fails if the default stops being applied.
- **`test_email_remembered_after_import`**: it reads the private `_seen_emails`, so it breaks on any honest refactor of how duplicates are tracked. `test_second_row_with_same_email_is_rejected` catches the same break through the public interface.
- **`test_write_csv_header`**: it writes `contacts_out.csv` into the current directory instead of `tmp_path`, so it leaves a file behind and depends on the working directory. `test_write_csv_round_trips_rows` also fails if the header is missing or wrong, because `DictReader` would read the first data row as the header.

## Change

- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` passes for any non-empty value, including the unnormalised input. Assert `== "+642155550100"`. The break it catches is `normalise` no longer calling `normalise_phone`, or calling it on the wrong field.
- **`test_normalise_phone_spaces`, `_dashes` and `_brackets`**: these three differ only in input, so make them one `@pytest.mark.parametrize` table. The table should also cover the two branches nothing tests now:
  - A leading `+` is kept: `"+64 21 555 0100"` gives `"+642155550100"`.
  - Input with no digits gives `""`: `"n/a"` and `""`.
  
  Dropping the `+` handling or the empty guard currently goes undetected.
- **`test_imported_count`**: it has two acts and two asserts, and neither checks the case that could break. `imported` is incremented only after validation passes, so moving the increment earlier would wrongly count rejected rows. Use a single `import_csv` call with one good row, one row missing its email and one duplicate, and assert `importer.imported == 1`.

## Not tested

These would each catch a real regression, so consider adding them:

- An email without `@` raising `bad email`.
- A missing name raising `missing name`.
- The `"missing name, email"` message when both are absent.

I haven't checked how the project's `test-vetting` skill treats these. This is my own reading of the rubric.
