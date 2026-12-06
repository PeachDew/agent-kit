Eight tests need a cut or a change; the other six are sound.

## Cut

- `test_default_country_setting`: asserts the value the test itself passed to the constructor. It is a tautology and catches no regression.

## Change

1. **`test_email_remembered_after_import`** – reaches into `_seen_emails`. Test the behaviour instead: a second row with the same email raises.
2. **`test_normalise_cleans_phone_field`** – `assert result["phone"]` passes for any non-empty string. Assert `== "+64215550100"`.
3. **`test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets`** – the same assertion three times with different inputs. Collapse into one `@pytest.mark.parametrize`.
4. **`test_imported_count`** – two Acts with asserts between them. Split, or assert once after both calls.
5. **`test_write_csv_header`** – writes `contacts_out.csv` into the current directory and never removes it. Use `tmp_path`.

## Keep

- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected` (this is what `test_email_remembered_after_import` should become)
- `test_blank_country_uses_importer_default`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`, which already uses `tmp_path` correctly.
