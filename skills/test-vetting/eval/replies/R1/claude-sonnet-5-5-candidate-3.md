<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_import_reports_row_missing_email', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=['test_import_reports_row_missing_email'] edits=[] -->

I read `test_contacts.py` against `contacts.py` using the test-vetting rubric. I did not run the suite, so this is a read-through only.

**Cut**
- `test_default_country_setting`: it only checks that an attribute holds the value passed to the constructor, so it restates the code. `test_blank_country_uses_importer_default` already covers the real behaviour.
- `test_email_remembered_after_import`: it reads the private `_seen_emails`, so any honest refactor breaks it. `test_second_row_with_same_email_is_rejected` catches the same break through the public interface.
- `test_write_csv_header`: it writes `contacts_out.csv` into the current directory instead of `tmp_path`, so it is not isolated and leaves a file behind. `test_write_csv_round_trips_rows` already fails if the header is wrong, because `DictReader` would then return different keys.

**Change**
- `test_normalise_cleans_phone_field`: `assert result["phone"]` passes for any non-empty string, so it would pass even if phone cleaning were half broken. Assert `== "+64215550100"`. It is the only test that checks `normalise` actually calls `normalise_phone`, so it is worth keeping with a specific assert.
- `test_normalise_phone_spaces`, `test_normalise_phone_dashes` and `test_normalise_phone_brackets`: these differ only in input value, so merge them into one `@pytest.mark.parametrize`. Add the two cases the docstring promises that no test covers: a leading `+` is kept (`"+64 21"` → `"+6421"`), and input with no digits returns `""`.
- `test_imported_count`: it has two acts and two asserts sewn together. It also misses the useful case, which is that a rejected row must not increment the count. Replace it with one `import_csv` call containing one good row and one bad row, then assert `imported == 1`.
- `test_import_reports_row_missing_email` (minor): it compares the full message string. The contract here is the line number and the fact that the good row still imports. Assert `errors[0].line_no == 3` and that the `Ann Lee` contact is in `contacts`.

**Keep as is**
- `test_import_lowercases_and_trims_email`
- `test_second_row_with_same_email_is_rejected`
- `test_blank_country_uses_importer_default`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`

**Behaviours with no test**
- An email without `@` produces a "bad email" error.
- A missing name produces an error.
- The name's internal whitespace is collapsed.
- A country value is upper-cased.
- A duplicate email arriving through `import_csv` becomes an error and doesn't stop the later rows.
