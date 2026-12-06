<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header', 'test_write_csv_round_trips_rows'] missed=['truthy_assert'] false=['test_write_csv_round_trips_rows'] edits=[] -->

All 14 tests pass. I ran them in a temporary copy because one of them writes a file into the working directory (see the last item). Six tests should be cut or changed.

**Cut**

- **`test_default_country_setting`**: It checks only that the constructor stores its argument. `test_blank_country_uses_importer_default` already covers the behaviour that depends on it (a blank country falls back to the default), so this test can't catch anything that one misses.
- **`test_email_remembered_after_import`**: It asserts on the private `_seen_emails` set. If that set were renamed or replaced with a dict, the test would fail even though nothing a caller sees had changed. `test_second_row_with_same_email_is_rejected` already tests the visible behaviour: a repeated email is rejected.
- **`test_write_csv_header`**:
  - It writes `contacts_out.csv` into the current directory and never removes it. That file is not in `.gitignore`, so every test run leaves an untracked file behind.
  - It is mostly redundant. `test_write_csv_round_trips_rows` already fails if a header name is wrong or missing, because `DictReader` takes its keys from the header.
  - The one thing it adds is a check on column order, which the round-trip test misses because comparing dicts ignores key order. If column order matters to whoever reads the CSV, move that check into the round-trip test using `tmp_path` instead of keeping this test.

**Change**

- **`test_normalise_cleans_phone_field`**: `assert result["phone"]` only checks that the value is non-empty, so it would still pass if `normalise` returned the phone unchanged. Assert the exact value: `== "+64215550100"`. That also makes it the only test of the rule that a leading `+` is kept.
- **`test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets`**: These three test one rule (drop every non-digit), so a bug would break all three at once. Merge them into one `@pytest.mark.parametrize` test. The rule the docstring states but no test covers is that input with no digits returns `''`. Add that as one more case, because it is the branch most likely to regress.
- **`test_imported_count`**: It only feeds valid rows. The likelier regression is counting a row that was rejected; for example, moving `self.imported += 1` above the duplicate check would still pass this test. Add a duplicate row and assert the count does not go up.

**Keep as they are:** `test_import_lowercases_and_trims_email`, `test_import_reports_row_missing_email`, `test_second_row_with_same_email_is_rejected`, `test_blank_country_uses_importer_default`, `test_rows_of_empty_cells_are_skipped`, `test_write_csv_round_trips_rows`. Each one pins down a specific behaviour and would fail if that behaviour broke.
