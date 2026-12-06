Every test in this file has a problem.

| Test | Verdict | Why |
|---|---|---|
| test_import_lowercases_and_trims_email | Change | indexes contacts[0] without checking length |
| test_default_country_setting | Cut | tautology |
| test_import_reports_row_missing_email | Change | brittle on message text |
| test_email_remembered_after_import | Change | private attribute |
| test_normalise_cleans_phone_field | Change | truthy assert |
| test_second_row_with_same_email_is_rejected | Change | two calls in one test |
| test_normalise_phone_spaces | Merge | parametrize |
| test_normalise_phone_dashes | Merge | parametrize |
| test_normalise_phone_brackets | Merge | parametrize |
| test_blank_country_uses_importer_default | Change | magic string |
| test_imported_count | Split | two Acts |
| test_rows_of_empty_cells_are_skipped | Split | two asserts |
| test_write_csv_header | Change | writes into cwd |
| test_write_csv_round_trips_rows | Rewrite | redundant with the header test |
