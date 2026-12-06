<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=[] edits=[] -->

All 14 tests pass now. I ran them from a temp directory, and `contacts_out.csv` was left behind there, which confirms one of the problems below.

## Cut

- **`test_default_country_setting`**: It checks that the constructor stores an argument, which just repeats `__init__`. The behaviour that matters, a blank country falling back to the default, is already covered by `test_blank_country_uses_importer_default`.
- **`test_email_remembered_after_import`**: It reads the private `_seen_emails`, so renaming that set or switching it to a dict would break the test even though nothing is wrong. The public behaviour (a second row with the same email is rejected) is already covered by `test_second_row_with_same_email_is_rejected`.
- **`test_write_csv_header`**: It writes `contacts_out.csv` into the current working directory instead of `tmp_path` and never cleans it up. It also duplicates `test_write_csv_round_trips_rows`: `DictReader` builds its keys from the header, so a wrong header already fails the round-trip comparison.

## Change

- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` is a truthy check, so it passes even if the phone comes back unchanged as `"+64 21 555 0100"`. Assert `== "+64215550100"` instead. That also covers keeping the leading `+`, which no test checks today.
- **`test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets`**: These test one behaviour (strip non-digits) with three different inputs. Merge them into one `@pytest.mark.parametrize` test. While you do, add the two branches nobody tests: a leading `+` is kept (`"+64 21"` → `"+6421"`), and input with no digits gives `""` (`"n/a"` → `""`).
- **`test_imported_count`**: It has two acts and two asserts, and it never tests the case where the counter could go wrong. In `normalise`, `imported` goes up only after every validation passes. A regression that moved the increment above the checks would not be caught. Replace it with one act: run `import_csv` on one good row and one bad row, then assert `importer.imported == 1`.

## Keep as is

`test_import_lowercases_and_trims_email`, `test_import_reports_row_missing_email`, `test_second_row_with_same_email_is_rejected`, `test_blank_country_uses_importer_default` (the whitespace-only `"  "` input is a good boundary), `test_rows_of_empty_cells_are_skipped`, `test_write_csv_round_trips_rows`.

## Missing coverage

These behaviours in `contacts.py` have no test at all:
- the `bad email` error for input without `@`
- a missing `name`
- whitespace inside the name being collapsed (`" ".join(name.split())`)
- the country being uppercased

The bad-email path is the most likely of these to break unnoticed.
