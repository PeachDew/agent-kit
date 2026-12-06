<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_second_row_with_same_email_is_rejected', 'test_write_csv_header'] missed=[] false=['test_second_row_with_same_email_is_rejected'] edits=[] -->

I couldn't run the suite because pytest isn't installed for the available `python3` (3.14), so this review comes from reading `test_contacts.py` against `contacts.py`.

## Cut

- **`test_default_country_setting`**: it only checks that the constructor stores its argument. The real behaviour is the default being applied to a row, and `test_blank_country_uses_importer_default` already tests that. Deleting this test loses nothing.
- **`test_email_remembered_after_import`**: it reads the private `_seen_emails`. Renaming the attribute or switching to a dict would break it even though behaviour is unchanged. `test_second_row_with_same_email_is_rejected` already covers the same behaviour (an email is remembered) through the public interface.
- **`test_write_csv_header`**: it writes `contacts_out.csv` into the working directory instead of `tmp_path`, so it leaves a file behind and depends on where pytest runs. It also duplicates the round-trip test: `csv.DictReader` takes its keys from the header, so a wrong header already fails `test_write_csv_round_trips_rows`.

## Change

- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` is a truthy check, so it passes even if the phone comes back unchanged. Assert `== "+64215550100"` instead. That would also make it the only test that checks the leading `+` is kept.
- **`test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets`**: all three would fail for the same bug (non-digits not removed), and they differ only in input. Merge them into one `@pytest.mark.parametrize` table. Add the untested branches to that table: a leading `+` is kept (`"+64 21"` → `"+6421"`), and input with no digits returns `""` (`"n/a"` → `""`).
- **`test_imported_count`**: it has two acts and asserts after each, and both halves would catch the same bug. What it misses is whether a rejected row increments the count. Replace it with a single act: call `import_csv` on one valid row and one invalid row, then `assert importer.imported == 1`.
- **`test_second_row_with_same_email_is_rejected`** (small change): keep it, since it covers both the duplicate rule and case-insensitive matching. After the `raises` block, also assert `importer.imported == 1` to show that the rejected row changed no state.

## Keep as is

- **`test_import_lowercases_and_trims_email`**
- **`test_import_reports_row_missing_email`**: it checks both the error message and the line numbering, which starts at 2 because the header is line 1, so it catches an off-by-one.
- **`test_blank_country_uses_importer_default`**: it uses `"AU"`, not the built-in `"NZ"`, so it shows the importer's own setting is used rather than the hard-coded value.
- **`test_rows_of_empty_cells_are_skipped`**: `errors == []` tells "skipped" apart from "reported as missing name, email".
- **`test_write_csv_round_trips_rows`**

## Gaps

These behaviours in `contacts.py` have no test:
- the `bad email` error for an address with no `@`
- spaces inside a name being collapsed (`"Ann   Lee"` → `"Ann Lee"`)
- the country code being uppercased (`"nz"` → `"NZ"`)

The missing `+` and no-digits cases are covered by the parametrize change above.
