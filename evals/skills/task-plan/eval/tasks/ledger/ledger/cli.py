"""Command-line interface: python3 -m ledger [--file PATH] COMMAND ...

main(argv) returns the process exit status: 0 on success, 1 when the
request cannot be carried out (bad amount, unknown id). Output goes to
stdout, error messages to stderr.
"""
import argparse
import datetime as dt
import sys

from ledger import report, storage
from ledger.models import Expense
from ledger.money import format_cents, parse_amount


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ledger")
    parser.add_argument("--file", default="ledger.json", help="ledger file (default: ledger.json)")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="record an expense")
    add.add_argument("amount", help="amount, e.g. 12.50")
    add.add_argument("description")
    add.add_argument("--date", help="YYYY-MM-DD (default: today)")

    lst = sub.add_parser("list", help="list expenses")
    lst.add_argument("--month", help="only this month, YYYY-MM")

    delete = sub.add_parser("delete", help="delete an expense by id")
    delete.add_argument("id", type=int)

    sub.add_parser("report", help="totals per month")
    return parser


def format_line(e: Expense) -> str:
    return f"{e.id:>4}  {e.date.isoformat()}  {format_cents(e.amount_cents):>10}  {e.description}"


def cmd_add(args) -> int:
    try:
        cents = parse_amount(args.amount)
        date = dt.date.fromisoformat(args.date) if args.date else dt.date.today()
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    expenses = storage.load(args.file)
    expense = Expense(id=storage.next_id(expenses), date=date, amount_cents=cents,
                      description=args.description)
    expenses.append(expense)
    storage.save(args.file, expenses)
    print(f"added {expense.id}")
    return 0


def cmd_list(args) -> int:
    expenses = storage.load(args.file)
    if args.month:
        expenses = [e for e in expenses if e.month == args.month]
    for e in sorted(expenses, key=lambda e: (e.date, e.id)):
        print(format_line(e))
    return 0


def cmd_delete(args) -> int:
    expenses = storage.load(args.file)
    kept = [e for e in expenses if e.id != args.id]
    if len(kept) == len(expenses):
        print(f"error: no expense with id {args.id}", file=sys.stderr)
        return 1
    storage.save(args.file, kept)
    print(f"deleted {args.id}")
    return 0


def cmd_report(args) -> int:
    print(report.render_monthly(storage.load(args.file)))
    return 0


COMMANDS = {"add": cmd_add, "list": cmd_list, "delete": cmd_delete, "report": cmd_report}


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return COMMANDS[args.command](args)
