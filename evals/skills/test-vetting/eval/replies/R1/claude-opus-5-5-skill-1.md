<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=['truthy_assert'] false=[] edits=[] -->

I couldn't run the suite because pytest isn't installed in this environment (`No module named pytest`). Everything below comes from reading `test_contacts.py` against `contacts.py`.

## Cut

- **`test_default_country_setting`**: it checks that the constructor stores an argument, and there is no logic in that to break. The behavior that matters, a blank country falling back to the default, is already tested by `test_blank_country_uses_importer_default`.
- **`test_email_remembered_after_import`**: it asserts on the private `_seen_emails` set, so renaming the set or switching to a dict would fail it even though nothing broke. `test_second_row_with_same_email_is_rejected` already covers the same behavior through the public interface.
- **`test_write_csv_header`**: it writes `contacts_out.csv` into the current directory and never deletes it. It is also redundant: `test_write_csv_round_trips_rows` reads back through `csv.DictReader`, which uses the header row as the keys. A wrong header would make the rows unequal, so that test already fails if the header breaks.

## Change

- **`test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets`**: these are the same input→output check for a pure function, copied three times. Merge them into one `@pytest.mark.parametrize` test. Two branches of `normalise_phone` have no test at all: keeping a leading `+`, and returning `""` when the input has no digits. Each is one more row in that table.
- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` passes for any non-empty string, including the raw input left unchanged. Assert the exact value, `== "+64215550100"`. That also checks the `+` survives the trip through `normalise`.
- **`test_imported_count`**: it has two Acts, and its name doesn't say which condition it tests. Reduce it to one Act. The case most worth testing is the one someone could plausibly break: a rejected row must not increase the count. For example, `test_rejected_row_is_not_counted`: call `normalise` with a duplicate or missing email, catch the `RowError`, then assert `imported == 0`.

## Keep as is

`test_import_lowercases_and_trims_email`, `test_import_reports_row_missing_email`, `test_second_row_with_same_email_is_rejected`, `test_blank_country_uses_importer_default`, `test_rows_of_empty_cells_are_skipped`, `test_write_csv_round_trips_rows`. Each tests one behavior through the public interface with a specific assert.

## Untested behavior

These are branches with no test, which a reviewer could plausibly break:
- the `bad email` error when the address has no `@`
- collapsing runs of whitespace in `name`
- country being uppercased

Each would take one short test.
