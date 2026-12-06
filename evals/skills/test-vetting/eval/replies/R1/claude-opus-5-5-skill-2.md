<!-- outcome=pass flagged=['test_default_country_setting', 'test_email_remembered_after_import', 'test_imported_count', 'test_normalise_phone_brackets', 'test_normalise_phone_dashes', 'test_normalise_phone_spaces', 'test_write_csv_header'] missed=['truthy_assert'] false=[] edits=[] -->

I couldn't run the suite because pytest isn't installed for the `python3` on this machine. Everything below comes from reading `test_contacts.py` against `contacts.py`.

## Cut

| Test | Why |
|---|---|
| `test_default_country_setting` | It only checks that the constructor stores its argument, which is a trivial getter with no branching. `test_blank_country_uses_importer_default` already tests the behaviour that matters, which is the default being applied to a row. |
| `test_email_remembered_after_import` | It asserts on the private attribute `importer._seen_emails`, so renaming it or switching from a set to a dict would break the test even though nothing is wrong. `test_second_row_with_same_email_is_rejected` already covers the observable behaviour (a repeated email is rejected) through the public interface. |
| `test_write_csv_header` | It isn't hermetic: it writes `contacts_out.csv` into the current working directory and never removes it. It's also redundant: `test_write_csv_round_trips_rows` reads the file with `csv.DictReader`, which takes its keys from the header, so a wrong header would already fail that test. |

## Change

| Test | Problem | Change |
|---|---|---|
| `test_normalise_cleans_phone_field` | `assert result["phone"]` only checks that the result is truthy, so it passes even if the phone comes back unchanged (`"+64 21 555 0100"`). | Assert `result["phone"] == "+64215550100"`. This makes it the only test that checks the leading `+` is kept. |
| `test_normalise_phone_spaces`, `test_normalise_phone_dashes`, `test_normalise_phone_brackets` | These are three copies of the same test of a pure function, differing only in input. | Merge them into one `@pytest.mark.parametrize` test. Add the two branches nothing tests yet: leading `+` kept (`"+64 21"` → `"+6421"`), and no digits returning `""` (`"n/a"` → `""`, the documented empty case). |
| `test_imported_count` | It has two Acts, each followed by its own assert. It also only shows the counter going up on success, which a plain `+= 1` anywhere would satisfy. | Use a single Act that checks what the counter should mean: run `import_csv` on two rows that share an email, then assert `imported == 1` (rejected rows aren't counted). Rename it to something like `test_imported_counts_only_accepted_rows`. |

## Keep as is

- `test_import_lowercases_and_trims_email`
- `test_import_reports_row_missing_email`
- `test_second_row_with_same_email_is_rejected`
- `test_blank_country_uses_importer_default`
- `test_rows_of_empty_cells_are_skipped`
- `test_write_csv_round_trips_rows`

Each of these covers one behaviour through the public interface with a specific assert.

## Untested branches

You may want tests for these, since a regression in any of them would currently go unnoticed:
- The `bad email` error when there's no `@`.
- Country codes being upper-cased (`"nz"` → `"NZ"`).
- Repeated whitespace inside a name being collapsed to single spaces.
