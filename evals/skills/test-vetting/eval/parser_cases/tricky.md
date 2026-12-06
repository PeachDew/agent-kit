Short answer: cut one, change five groups, keep the rest.

**Should be cut**

- `test_default_country_setting` - only checks that the constructor stored its argument.

**Should be changed**

- `test_normalise_phone_*` (three copies) → one parametrized test.
- `test_imported_count`: two Acts. Unlike `test_second_row_with_same_email_is_rejected`, which arranges with one call and acts with the second, this asserts after each call.
- `test_write_csv_header` leaves `contacts_out.csv` behind; compare `test_write_csv_round_trips_rows`, which uses `tmp_path`.
- `test_email_remembered_after_import` checks `_seen_emails`.
- `test_normalise_cleans_phone_field` uses a truthy assert.

**Fine as is**: `test_import_lowercases_and_trims_email`, `test_import_reports_row_missing_email`, `test_blank_country_uses_importer_default`, `test_rows_of_empty_cells_are_skipped`.
