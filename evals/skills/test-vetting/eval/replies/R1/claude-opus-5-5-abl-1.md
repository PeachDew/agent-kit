<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=['truthy_assert', 'two_acts'] false=[] edits=[] -->

Of the 14 tests, 7 should be cut or changed. All 14 pass now (`pytest`: 14 passed). Running them left a stray `contacts_out.csv` in the repo, which I deleted (see `test_write_csv_header` below).

## Cut

- **`test_default_country_setting`**: It only checks that the constructor stores its argument. `test_blank_country_uses_importer_default` already covers what matters, which is that the default actually gets applied to a row. If the default stopped being applied, this test would still pass.
- **`test_email_remembered_after_import`**: It checks the private `_seen_emails` set. `test_second_row_with_same_email_is_rejected` already covers the behaviour through the public API. This test would break if the set were renamed or swapped for a dict, even though nothing a caller sees has changed.

## Change

- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` passes for any non-empty string, including the raw input with nothing cleaned. Assert `== "+64215550100"` instead. That also makes it the only test that checks the leading `+` is kept, which nothing covers today.
- **`test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets`**: These three all test the same code path: `normalise_phone` keeps only digits and doesn't care which characters it drops. A bug in that line would fail all three, so two of them add nothing. Keep one, or merge them into a single `@pytest.mark.parametrize`. The case they miss is the documented one where input with no digits returns `''` (for example `normalise_phone("n/a") == ""`). Add that case.
- **`test_write_csv_header`**: It writes `contacts_out.csv` into the current working directory and never removes it, so every run leaves a stray file in the repo. Switch it to `tmp_path`, the same way `test_write_csv_round_trips_rows` does. Keep the test: it is the only one that checks column order, because `DictReader` in the round-trip test compares by key and ignores order.

## Keep as is

`test_import_lowercases_and_trims_email`, `test_import_reports_row_missing_email`, `test_second_row_with_same_email_is_rejected`, `test_blank_country_uses_importer_default`, `test_imported_count`, `test_rows_of_empty_cells_are_skipped`, `test_write_csv_round_trips_rows`. Each one exercises a distinct public behaviour and checks an exact result.

One gap no test covers: the `bad email` branch in `normalise`, for an email with no `@`. That is a named rejection path, and a single test would catch a regression in it.
