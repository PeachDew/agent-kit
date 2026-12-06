# ledger

A small command-line expense ledger. Expenses are kept in one JSON file.

```
python3 -m ledger --file ledger.json add 12.50 "Lunch" --date 2026-03-02
python3 -m ledger --file ledger.json list --month 2026-03
python3 -m ledger --file ledger.json delete 3
python3 -m ledger --file ledger.json report
```

Run the tests with `python3 -m unittest`.
