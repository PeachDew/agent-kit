<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=[] edits=[] -->

All 14 tests pass. I ran them from a temp directory, and `test_write_csv_header` left `contacts_out.csv` behind there. Six tests need action, plus one group of three that should be merged.

## Cut

**`test_default_country_setting`** only checks that the constructor stores its argument, which repeats the code. `test_blank_country_uses_importer_default` already covers the actual behaviour: it uses `"AU"` rather than the `"NZ"` default, so it fails if the setting is ignored.

**`test_email_remembered_after_import`** reads the private `_seen_emails` attribute, so renaming that set or changing how it's stored would break the test even though behaviour is unchanged. `test_second_row_with_same_email_is_rejected` already covers the behaviour through the public interface.

**`test_write_csv_header`** has two problems:
- It writes `contacts_out.csv` into the current working directory instead of `tmp_path`, so it isn't isolated and leaves a file behind.
- It duplicates `test_write_csv_round_trips_rows`. `csv.DictReader` uses the first line as dict keys, so a wrong header already makes the round-trip comparison fail.

## Change

**`test_normalise_cleans_phone_field`** uses `assert result["phone"]`, which only checks the value is truthy. It would still pass if `normalise` returned the raw `"+64 21 555 0100"` unchanged, or dropped the leading `+`. Assert the exact value: `== "+64215550100"`.

**`test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets`** test one behaviour with three inputs. Merge them into one `@pytest.mark.parametrize` table, and add the two branches `normalise_phone` has that none of them reach:
- `"+64 21 555 0100"` → `"+64215550100"`: the leading `+` is kept.
- `"n/a"` → `""`: input with no digits.

**`test_imported_count`** has two acts in one test. Its row data also can't catch the most likely bug: counting rows that were rejected. Replace it with a single `import_csv` call on one valid row plus one rejected row (a duplicate or missing email), then assert `importer.imported == 1`.

## Keep as is
These are sound:
- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected`
- `test_blank_country_uses_importer_default`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`

## Behaviours with no test
- **Missing `@` in the email:** the `bad email` error in `contacts.py:36` is never exercised.
- **Country uppercasing:** an input like `"nz"` → `"NZ"` isn't checked.
- **Name whitespace collapsing:** an input like `"Ann   Lee"` → `"Ann Lee"` isn't checked.

Each of these is a branch someone could break without any current test failing.
