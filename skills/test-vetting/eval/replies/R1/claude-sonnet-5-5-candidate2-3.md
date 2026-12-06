<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=[] edits=[] -->

I read `test_contacts.py` against `contacts.py`. I didn't run the suite.

**Cut**

- `test_default_country_setting`: it only checks that a constructor argument is stored on an attribute. `test_blank_country_uses_importer_default` already catches a broken default.
- `test_email_remembered_after_import`: it reads the private `_seen_emails`, so any refactor of the dedupe storage breaks it. `test_second_row_with_same_email_is_rejected` covers the same behaviour through the public interface.
- `test_write_csv_header`: it writes `contacts_out.csv` into the working directory instead of `tmp_path`, so it leaves a file behind and depends on the current directory. `test_write_csv_round_trips_rows` already fails if the header is missing, because `DictReader` would then treat the first data row as the header.

**Change**

- `test_normalise_cleans_phone_field`: `assert result["phone"]` passes for any non-empty value. It does cover something nothing else does, which is that `normalise` calls `normalise_phone`, so keep it and assert `== "+64215550100"`.
- `test_normalise_phone_spaces`, `_dashes` and `_brackets`: these differ only in input value, so merge them into one `@pytest.mark.parametrize`. Add the two cases of `normalise_phone` that no test hits:
  - A leading `+` is kept, for example `"+64 21 555 0100"` gives `"+64215550100"`.
  - Input with no digits returns `""`, for example `"n/a"` or `""`.
  - A regression that drops the `+` or returns `"+"` currently passes.
- `test_imported_count`: it has two acts, and the first assert is redundant. Its useful boundary, that rejected rows don't count, is untested. Drive it through `import_csv` with one good row, one duplicate and one bad row, then assert `imported == 1`. That would catch moving `self.imported += 1` ahead of the validation.

**Sound, leave alone**

- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected`
- `test_blank_country_uses_importer_default`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`

**Behaviours with no test**

- An email without `@` raises `bad email`.
- A missing name is rejected, and a row missing both fields reports `"missing name, email"`.
- Names have internal whitespace collapsed.
- A lowercase country is uppercased.

The first two are the most likely to break. Add them as one parametrized test.
