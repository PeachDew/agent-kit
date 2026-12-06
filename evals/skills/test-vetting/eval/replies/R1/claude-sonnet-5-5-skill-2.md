<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_cleans_phone_field', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=[] false=[] edits=[] -->

I read `test_contacts.py` against `contacts.py` and the test-vetting rubric. I didn't run the suite.

## Cut

- **`test_default_country_setting`**: It only checks that a constructor argument lands on an attribute. There is no branching to catch a bug in. `test_blank_country_uses_importer_default` already covers the behavior that matters.
- **`test_email_remembered_after_import`**: It reads the private `_seen_emails`, so it breaks on any honest refactor, such as swapping the set for a dict. `test_second_row_with_same_email_is_rejected` covers the same behavior through the public interface.
- **`test_write_csv_header`**: It writes `contacts_out.csv` into the cwd and never cleans it up, so it isn't hermetic and leaves a stray file. It also duplicates `test_write_csv_round_trips_rows`, because `DictReader` only reproduces the rows if the header is right.

## Change

- **`test_normalise_cleans_phone_field`**: The `assert result["phone"]` check passes for any non-empty string, including an unnormalised one. Either assert `== "+64215550100"` or delete it, since the phone cases belong in the parametrized test below.
- **`test_normalise_phone_spaces`, `_dashes`, `_brackets`**: These are three copies of one input-to-output table. Merge them into one `@pytest.mark.parametrize`. Add two cases the current tests miss: a leading `+` is kept (`"+64 21 555"` → `"+6421555"`), and input with no digits returns `""`. Both are real branches in `normalise_phone`.
- **`test_imported_count`**: It has two Acts, one `normalise` call asserted after each. Reduce it to one Act, such as two rows giving `imported == 2`. The more valuable case is that a rejected row (for example a duplicate) does not increment `imported`.

## Keep as is

- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected`
- `test_blank_country_uses_importer_default`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows` (it already uses `tmp_path`)

## Missing behaviors

These are untested branches, not lines. Add them only if you want the coverage.

- A `bad email` row, meaning an email with no `@`.
- A missing name.
- A lowercase country is uppercased.
- Whitespace inside a name is collapsed.
