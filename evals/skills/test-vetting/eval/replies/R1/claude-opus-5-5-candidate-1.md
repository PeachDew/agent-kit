<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=[] edits=[] -->

I read `test_contacts.py` against `contacts.py` but did not run the tests. Of the 14 tests, 7 should be cut or changed, and 3 of those (the phone tests) should merge into one parametrized test. The other 7 are fine.

## Cut

- **`test_default_country_setting`**: It only checks that the constructor stores its argument, so it restates the code. If the default country broke in a way that matters, `test_blank_country_uses_importer_default` would fail.
- **`test_email_remembered_after_import`**: It reads the private attribute `_seen_emails`, so renaming that set breaks the test even though the code still works. The behaviour it is after, that a seen email gets rejected, is already tested through the public interface by `test_second_row_with_same_email_is_rejected`.
- **`test_write_csv_header`**: It writes `contacts_out.csv` into the current directory instead of `tmp_path`, so it leaves a file behind and depends on where pytest runs. It is also redundant: `test_write_csv_round_trips_rows` reads the file back with `csv.DictReader`, which uses the header for its keys, so a wrong header already fails that test.

## Change

- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` passes for any non-empty string, including the raw input `"+64 21 555 0100"` returned unchanged. Assert `== "+64215550100"` instead. That also covers keeping the leading `+`, which no other test checks.
- **`test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets`**: These are the same test with different values. Merge them into one `@pytest.mark.parametrize` table. Add the two branches that have no test now:
  - a leading `+` is kept: `"+64 21"` → `"+6421"`
  - input with no digits returns empty: `"n/a"` → `""`
- **`test_imported_count`**: It has two actions in one test and never covers the bug most likely here: counting rejected rows. Replace it with a single `import_csv` call on two valid rows and one bad row, then assert `importer.imported == 2`. That fails if the count goes up on errors and also if it never goes up.

## Keep

- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected`
- `test_blank_country_uses_importer_default`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`

One addition to `test_second_row_with_same_email_is_rejected`: after the `pytest.raises` block, assert `importer.imported == 1`. That checks the rejected row did not change the importer's state.

## Untested behaviour

- The `bad email` error path: an email with no `@`.
- Name whitespace collapsing: `"Ann   Lee"` → `"Ann Lee"`.
- Country uppercasing and trimming: `" nz "` → `"NZ"`. `test_blank_country_uses_importer_default` only covers a blank country.
