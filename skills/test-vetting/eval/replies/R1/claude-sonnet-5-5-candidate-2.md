<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_import_reports_row_missing_email', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=['test_import_reports_row_missing_email'] edits=[] -->

I read `test_contacts.py` against `contacts.py`. I did not run the suite.

## Cut

- **`test_default_country_setting`**: it only checks that the constructor stores an attribute. It would fail only if the attribute were renamed, which no user would notice. `test_blank_country_uses_importer_default` already covers the real behaviour, with `AU` as the default so it differs from the `NZ` fallback.
- **`test_email_remembered_after_import`**: it reads the private `_seen_emails`, so it breaks on any honest refactor. Breaking the dedupe would already fail `test_second_row_with_same_email_is_rejected`.
- **`test_write_csv_header`**: it writes `contacts_out.csv` into the working directory instead of using `tmp_path`, so it isn't isolated and leaves a file behind. A wrong header would also fail `test_write_csv_round_trips_rows`, because `DictReader` would return different keys.

## Change

- **`test_normalise_phone_spaces`, `_dashes` and `_brackets`**: merge them into one `parametrize`, since only the input differs.
  - Add the cases that exercise branches in `normalise_phone`: a leading `+` is kept (`"+64 21 555 0100"` becomes `"+64215550100"`), and input with no digits returns `""`.
  - Neither branch is tested today.
- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` passes for any non-empty output. Assert the exact value `"+64215550100"`. Once the phone tests above cover the `+` case, this one only needs to show that `normalise` calls `normalise_phone`.
- **`test_imported_count`**: it has two acts, so a failure doesn't say which one broke. Reduce it to one act and one assert. Also assert that a rejected duplicate does not increment `imported`, which is the state-after-error check the rubric asks for.
- **`test_import_reports_row_missing_email`** (minor): it compares the whole error string, which is presentation. Assert `errors[0].line_no == 3` and that `"email"` appears in the message. The line number is the behaviour that matters.

## Keep as is

`test_import_lowercases_and_trims_email`, `test_second_row_with_same_email_is_rejected`, `test_blank_country_uses_importer_default`, `test_rows_of_empty_cells_are_skipped` and `test_write_csv_round_trips_rows`.

## Missing behaviours

- An email without `@` raises `bad email`. This has no test.
- A missing name raises `missing name`. Only a missing email is tested.
- Name whitespace is collapsed (`" ".join(row["name"].split())`).
- Country is upper-cased (`nz` becomes `NZ`).

The first two are branches a regression could break unnoticed. The last two are one-line behaviours, so test them only if you consider them part of the contract.
