<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=[] edits=[] -->

I couldn't run the suite because pytest isn't installed for `python3` here. Everything below comes from reading `test_contacts.py` against `contacts.py`.

## Cut

- **`test_default_country_setting`**: It only checks that the constructor saved its argument, which repeats the code. The default-country behaviour is already tested properly by `test_blank_country_uses_importer_default`, which uses `"AU"` instead of the built-in `"NZ"`, so a broken default would fail there.
- **`test_email_remembered_after_import`**: It reads the private `_seen_emails`, so renaming that attribute or changing how it's stored would break the test even though nothing is wrong. `test_second_row_with_same_email_is_rejected` already covers the same thing (seen emails must be remembered) through the public interface.
- **`test_write_csv_header`**: `test_write_csv_round_trips_rows` already covers it. `csv.DictReader` takes its keys from the header row, so a wrong or missing header fails the round-trip test too. This test also writes `contacts_out.csv` into the current directory instead of `tmp_path`, so it leaves a file behind and depends on the working directory.

## Change

- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` passes for any string that isn't empty. It would still pass if `normalise` didn't clean the number at all and returned `"+64 21 555 0100"`. Change it to `== "+64215550100"`. That catches both a missing call to `normalise_phone` and a dropped leading `+`.
- **`test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets`**: `normalise_phone` removes every non-digit the same way, so all three fail for the same break. They are one test written three times. Merge them into one `@pytest.mark.parametrize` table and add the two branches nothing tests yet:
  - keeping the leading `+` (`"+64 21"` → `"+6421"`)
  - input with no digits returning `""` (`" - "` → `""`)
- **`test_imported_count`**: It has two acts with an assert after each, and it misses the case where the count can go wrong: a rejected row must not be counted. Make it one test that counts a valid row, then a duplicate that raises `RowError`, and asserts `importer.imported == 1`. That catches the increment being moved above the validation checks.

## Keep as is

`test_import_lowercases_and_trims_email`, `test_import_reports_row_missing_email`, `test_second_row_with_same_email_is_rejected`, `test_blank_country_uses_importer_default`, `test_rows_of_empty_cells_are_skipped`, `test_write_csv_round_trips_rows`.

## Behaviour with no test

- The `"bad email"` error for an address without `@` (`contacts.py:36`).
- Collapsing extra whitespace inside names (`contacts.py:43`).
- Upper-casing the country code (`contacts.py:46`).

Each is a branch someone could break without any current test failing.
