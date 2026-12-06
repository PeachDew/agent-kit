<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=[] edits=[] -->

I read `test_contacts.py` against `contacts.py` and the test-vetting rubric. I didn't run the suite.

## Cut

- **`test_default_country_setting`**: it asserts that a constructor argument is stored on `importer.default_country`. That has no branching, so it only restates the implementation. `test_blank_country_uses_importer_default` already covers the real behavior.
- **`test_email_remembered_after_import`**: it asserts on the private `_seen_emails`, so any honest refactor breaks it, such as changing the set to a dict. `test_second_row_with_same_email_is_rejected` already checks the behavior through the public interface.
- **`test_write_csv_header`**: it writes `contacts_out.csv` into the current directory and never cleans it up, so it isn't hermetic and it leaves a file behind. It is also redundant. `test_write_csv_round_trips_rows` reads the file with `DictReader`, which takes its keys from the header, so a wrong header would fail that test.

## Change

- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` passes for any non-empty string, so a half-broken cleaner still passes. Assert `== "+642155550100"`, or cut it, since the `normalise_phone` tests already cover cleaning.
- **`test_imported_count`**: it has two Acts, each followed by an assertion. A failure doesn't tell you which call broke, and the second assertion can hide the first. Reduce it to one Act, for example two rows then `assert importer.imported == 2`. Better, add a case where a rejected row does not increment the count, which is a regression someone could plausibly cause.
- **`test_normalise_phone_spaces`, `_dashes` and `_brackets`**: these are the same pure function with different inputs. Merge them into one `@pytest.mark.parametrize` table. Add the two branches in `normalise_phone` that nothing tests: a leading `+` is kept (`"+64 21"` → `"+6421"`), and input with no digits returns `""`.

## Keep

- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected`
- `test_blank_country_uses_importer_default`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`: it correctly uses `tmp_path`.

## Missing behaviors

- The `bad email` branch (no `@`) is untested.
- A row missing `name` is untested. Only the missing-email case exists, and the combined `missing name, email` message is also uncovered.
- A whitespace-only phone is untested.

I would add the bad-email and missing-name cases, and skip the rest.
