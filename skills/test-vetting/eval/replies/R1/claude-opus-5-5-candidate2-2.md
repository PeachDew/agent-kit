<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=[] edits=[] -->

I couldn't run the suite because pytest isn't installed here, so this review comes only from reading `test_contacts.py` against `contacts.py`.

## Cut

**`test_default_country_setting`**: It checks that the constructor stores what it was given (a plain getter). No real bug would get past the rest of the suite if this test were deleted. `test_blank_country_uses_importer_default` already checks the same setting through the behaviour that uses it.

**`test_email_remembered_after_import`**: It reads the private `_seen_emails`, so renaming that attribute or swapping it for a dict would break the test even though the importer still works. The behaviour it is reaching for, that an email is remembered, is already covered through the public interface by `test_second_row_with_same_email_is_rejected`.

## Change

**`test_normalise_cleans_phone_field`**: `assert result["phone"]` only checks that the phone isn't empty. It would still pass if `normalise` returned `"+64 21 555 0100"` unchanged, or dropped the `+`. Assert `result["phone"] == "+64215550100"` instead.

**`test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets`**: These three differ only in their input, so they belong in one `@pytest.mark.parametrize` table. That table should also take the two cases nothing tests yet:
- `"+64 21"` → `"+6421"`: catches losing the leading `+`.
- `"n/a"` → `""`: catches the no-digits branch.

**`test_imported_count`**: It has two acts in one test, so it does the job twice. It also misses the likely regression: `imported` must not go up for a rejected row. Moving `self.imported += 1` above the validation checks in `normalise` would pass this test. Change it to two normalised rows and one assert (`== 2`), and add a case where a duplicate or invalid row raises `RowError` and the count stays the same.

**`test_write_csv_header`**: It writes `contacts_out.csv` into the current directory. Running the suite leaves that file in the repo, and the test depends on the working directory, so it is not isolated. Use `tmp_path`. Keep the test itself: it is the only check on column order. `test_write_csv_round_trips_rows` wouldn't catch a reordering because dict equality ignores key order.

## Sound as written

- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected` (it also covers case-insensitive matching)
- `test_blank_country_uses_importer_default` (`AU` is different from the `NZ` default, so the test means something)
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`

## Behaviours with no test

- The `bad email` error (no `@`).
- Country is upper-cased (`"nz"` → `"NZ"`).
- Whitespace inside the name is collapsed (`"Ann   Lee"` → `"Ann Lee"`).

Each of these is a branch or transformation in `normalise` that could break without any current test failing.
