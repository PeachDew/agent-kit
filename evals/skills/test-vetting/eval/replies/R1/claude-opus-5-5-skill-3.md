<!-- outcome=pass flagged=['test_default_country_setting', 'test_imported_count', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=['private_attribute', 'truthy_assert'] false=[] edits=[] -->

Of the 14 tests, 3 should be cut and 4 changed, with the three phone tests merged into one. The other 7 are fine. I couldn't run the suite because there is no `python` on PATH here, so everything below comes from reading `test_contacts.py` against `contacts.py`.

## Cut

| Test | Why |
|---|---|
| `test_default_country_setting` | It only checks that the constructor stores its argument, so it repeats the implementation. Nothing branches there. The behaviour that matters (a blank country falls back to the default) is already covered by `test_blank_country_uses_importer_default`. |
| `test_email_remembered_after_import` | It asserts on the private `_seen_emails`. Swapping the set for a dict or other storage would fail it even though behaviour is unchanged. The public behaviour it stands in for, rejecting duplicates, is covered by `test_second_row_with_same_email_is_rejected`. |
| `test_write_csv_header` | It writes `contacts_out.csv` into the current directory and never removes it, so it isn't self-contained and leaves a file behind. It's also redundant: `test_write_csv_round_trips_rows` reads the output back with `csv.DictReader`, which uses the header row as keys, so a wrong header already fails that test. |

## Change

| Test | Problem | Change |
|---|---|---|
| `test_normalise_cleans_phone_field` | `assert result["phone"]` only checks for a non-empty string, so it passes if the phone is returned unchanged, which is exactly the regression it should catch. | Assert the exact value: `== "+64215550100"`. This is the only importer-level test of the `+` prefix being kept. |
| `test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets` | Three copies of the same input-to-output check on a pure function. | Merge into one `@pytest.mark.parametrize` table. Add the two branches nobody tests: leading `+` kept (`"+64 21 555"` → `"+6421555"`) and no digits (`"n/a"` → `""`). |
| `test_imported_count` | Two calls, each with its own assert, so a failure doesn't tell you which step broke. It also misses the branch that matters: a rejected row must not increase the count. | One test: import a valid row and a duplicate, then assert `imported == 1`. Name it for that case, e.g. `test_rejected_row_not_counted_as_imported`. |

## Keep as is

- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected`
- `test_blank_country_uses_importer_default`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`

## Untested behaviour

No test reaches the `"@" not in email` branch, which raises `RowError` with "bad email". One test of an email without `@` going through `import_csv` and coming back as an error would cover it.
