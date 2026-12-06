"""Normalise contact rows from a CSV export."""
import csv
import io

REQUIRED = ("name", "email")
FIELDS = ["name", "email", "phone", "country"]


class RowError(ValueError):
    def __init__(self, line_no, message):
        super().__init__(f"line {line_no}: {message}")
        self.line_no = line_no


def normalise_phone(raw):
    """Digits only, keeping a leading +; '' when raw has no digits."""
    raw = raw.strip()
    digits = "".join(c for c in raw if c.isdigit())
    if not digits:
        return ""
    return ("+" if raw.startswith("+") else "") + digits


class ContactImporter:
    def __init__(self, default_country="NZ"):
        self.default_country = default_country
        self.imported = 0
        self._seen_emails = set()

    def normalise(self, row, line_no):
        """Return a cleaned copy of row, or raise RowError."""
        missing = [f for f in REQUIRED if not (row.get(f) or "").strip()]
        if missing:
            raise RowError(line_no, "missing " + ", ".join(missing))
        email = row["email"].strip().lower()
        if "@" not in email:
            raise RowError(line_no, f"bad email {email!r}")
        if email in self._seen_emails:
            raise RowError(line_no, f"duplicate email {email!r}")
        self._seen_emails.add(email)
        self.imported += 1
        return {
            "name": " ".join(row["name"].split()),
            "email": email,
            "phone": normalise_phone(row.get("phone") or ""),
            "country": (row.get("country") or "").strip().upper() or self.default_country,
        }

    def import_csv(self, text):
        """Return (contacts, errors). Blank rows are skipped; bad rows become errors."""
        contacts, errors = [], []
        for line_no, row in enumerate(csv.DictReader(io.StringIO(text)), start=2):
            if not any((v or "").strip() for v in row.values()):
                continue
            try:
                contacts.append(self.normalise(row, line_no))
            except RowError as e:
                errors.append(e)
        return contacts, errors


def write_csv(contacts, path):
    """Write contacts to path with a header row."""
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(contacts)
