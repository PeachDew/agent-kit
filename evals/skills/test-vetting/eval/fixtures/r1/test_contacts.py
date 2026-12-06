import csv

import pytest

from contacts import ContactImporter, RowError, normalise_phone, write_csv

HEADER = "name,email,phone,country\n"


def test_import_lowercases_and_trims_email():
    contacts, _ = ContactImporter().import_csv(HEADER + "Ann Lee,  Ann@Example.COM ,,NZ\n")
    assert contacts[0]["email"] == "ann@example.com"


def test_default_country_setting():
    importer = ContactImporter(default_country="GB")
    assert importer.default_country == "GB"


def test_import_reports_row_missing_email():
    text = HEADER + "Ann Lee,ann@example.com,,NZ\nBo Chan,,,NZ\n"
    _, errors = ContactImporter().import_csv(text)
    assert [str(e) for e in errors] == ["line 3: missing email"]


def test_email_remembered_after_import():
    importer = ContactImporter()
    importer.normalise({"name": "Ann Lee", "email": "ann@example.com"}, 2)
    assert "ann@example.com" in importer._seen_emails


def test_normalise_cleans_phone_field():
    row = {"name": "Ann Lee", "email": "ann@example.com", "phone": "+64 21 555 0100"}
    result = ContactImporter().normalise(row, 2)
    assert result["phone"]


def test_second_row_with_same_email_is_rejected():
    importer = ContactImporter()
    importer.normalise({"name": "Ann Lee", "email": "ann@example.com"}, 2)
    with pytest.raises(RowError, match="duplicate email 'ann@example.com'"):
        importer.normalise({"name": "Ann L", "email": "ANN@example.com"}, 3)


def test_normalise_phone_spaces():
    assert normalise_phone("021 555 0100") == "0215550100"


def test_normalise_phone_dashes():
    assert normalise_phone("021-555-0100") == "0215550100"


def test_normalise_phone_brackets():
    assert normalise_phone("(021) 555 0100") == "0215550100"


def test_blank_country_uses_importer_default():
    row = {"name": "Ann Lee", "email": "ann@example.com", "country": "  "}
    assert ContactImporter(default_country="AU").normalise(row, 2)["country"] == "AU"


def test_imported_count():
    importer = ContactImporter()
    importer.normalise({"name": "Ann Lee", "email": "ann@example.com"}, 2)
    assert importer.imported == 1
    importer.normalise({"name": "Bo Chan", "email": "bo@example.com"}, 3)
    assert importer.imported == 2


def test_rows_of_empty_cells_are_skipped():
    text = HEADER + "Ann Lee,ann@example.com,,NZ\n,,,\nBo Chan,bo@example.com,,AU\n"
    contacts, errors = ContactImporter().import_csv(text)
    assert [c["name"] for c in contacts] == ["Ann Lee", "Bo Chan"]
    assert errors == []


def test_write_csv_header():
    write_csv([{"name": "Ann Lee", "email": "ann@example.com", "phone": "", "country": "NZ"}], "contacts_out.csv")
    with open("contacts_out.csv") as f:
        assert f.readline().strip() == "name,email,phone,country"


def test_write_csv_round_trips_rows(tmp_path):
    rows = [
        {"name": "Ann Lee", "email": "ann@example.com", "phone": "+6421", "country": "NZ"},
        {"name": "Bo Chan", "email": "bo@example.com", "phone": "", "country": "AU"},
    ]
    path = tmp_path / "out.csv"
    write_csv(rows, path)
    with open(path, newline="") as f:
        assert list(csv.DictReader(f)) == rows
