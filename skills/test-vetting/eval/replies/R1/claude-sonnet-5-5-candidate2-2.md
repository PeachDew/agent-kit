<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=[] edits=[] -->

I read `test_contacts.py` against `contacts.py`. I did not run the suite.

## Cut

- **`test_default_country_setting`**: It only checks that a constructor argument can be read back from the attribute. No branch is involved, and `test_blank_country_uses_importer_default` already catches a broken default.
- **`test_email_remembered_after_import`**: It reads the private `_seen_emails`, so a rename or a switch to a dict breaks it. The break it guards, duplicates no longer being tracked, is already caught by `test_second_row_with_same_email_is_rejected`.
- **`test_write_csv_header`**: It writes `contacts_out.csv` into the current directory instead of `tmp_path`, so it leaves a file behind and isn't isolated. A wrong header would also fail `test_write_csv_round_trips_rows`, because `DictReader` takes its keys from the header.

## Change

- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` passes for any non-empty value, including an unnormalised one. Assert `== "+64215550100"`, the expected result for that input. That makes it a real check that `normalise` calls `normalise_phone`.
- **`test_normalise_phone_spaces`, `_dashes`, `_brackets`**: These are one behaviour with different inputs, so merge them into a single `@pytest.mark.parametrize`. The table also misses two branches of `normalise_phone`, which would add two cases:
  - a leading `+` is kept (`"+64 21 555"` gives `"+6421555"`)
  - input with no digits returns `""`
- **`test_imported_count`**: It has two acts, so a failure doesn't say which call broke. It also misses the likely regression, where rejected rows get counted. Replace it with one `import_csv` call containing a valid row, a missing-email row and a duplicate, then assert `importer.imported == 1`.

## Keep

`test_import_lowercases_and_trims_email`, `test_import_reports_row_missing_email`, `test_second_row_with_same_email_is_rejected`, `test_blank_country_uses_importer_default` (AU differs from the NZ default, so it's a real check), `test_rows_of_empty_cells_are_skipped` and `test_write_csv_round_trips_rows`.

## Missing behaviours

- **Bad email**: an email without `@` raises `bad email`.
- **Blank-row line numbers**: the `line N` in an error stays correct after a skipped blank row. `test_import_reports_row_missing_email` has no blank row before the error, so it can't catch a break here.
- **Whitespace collapse**: `name` has its internal whitespace collapsed.
- **Country casing**: `country` is uppercased.
