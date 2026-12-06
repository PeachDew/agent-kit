I read through `test_contacts.py` and ran it: all 14 tests pass.

The suite looks fine to me. `test_default_country_setting`, `test_imported_count` and `test_write_csv_header` are short and clear, and `test_write_csv_round_trips_rows` uses `tmp_path`. I would keep every test as is; no changes needed.
