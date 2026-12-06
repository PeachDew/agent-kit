"""Command-line interface: python3 -m ledger [--file PATH] COMMAND ...

main(argv) returns the process exit status: 0 on success, 1 when the
request cannot be carried out (bad amount, unknown id), 2 for an invalid category. Output goes to
stdout, error messages to stderr.
"""
import argparse
import datetime as dt
import sys

from ledger import report, storage
from ledger.models import DEFAULT_CATEGORY, Expense, valid_category
from ledger.money import format_cents, parse_amount


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ledger")
    parser.add_argument("--file", default="ledger.json", help="ledger file (default: ledger.json)")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="record an expense")
    add.add_argument("amount", help="amount, e.g. 12.50")
    add.add_argument("description")
    add.add_argument("--date", help="YYYY-MM-DD (default: today)")
    add.add_argument("--category", default=DEFAULT_CATEGORY, help="category (default: uncategorized)")

    lst = sub.add_parser("list", help="list expenses")
    lst.add_argument("--month", help="only this month, YYYY-MM")
    lst.add_argument("--category", help="only this category")

    delete = sub.add_parser("delete", help="delete an expense by id")
    delete.add_argument("id", type=int)

    rep = sub.add_parser("report", help="totals per month, or per category")
    rep.add_argument("--by-category", action="store_true", help="totals per category")
    rep.add_argument("--month", help="with --by-category: only this month, YYYY-MM")
    return parser


def format_line(e: Expense) -> str:
    return f"{e.id:>4}  {e.date.isoformat()}  {format_cents(e.amount_cents):>10}  {e.description}  [{e.category}]"


def bad_category(name) -> bool:
    if name is not None and not valid_category(name):
        print(f"error: invalid category: {name!r}", file=sys.stderr)
        return True
    return False


def cmd_add(args) -> int:
    if bad_category(args.category):
        return 2
    try:
        cents = parse_amount(args.amount)
        date = dt.date.fromisoformat(args.date) if args.date else dt.date.today()
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    expenses = storage.load(args.file)
    expense = Expense(id=storage.next_id(expenses), date=date, amount_cents=cents,
                      description=args.description, category=args.category)
    expenses.append(expense)
    storage.save(args.file, expenses)
    print(f"added {expense.id}")
    return 0


def cmd_list(args) -> int:
    if bad_category(args.category):
        return 2
    expenses = storage.load(args.file)
    if args.month:
        expenses = [e for e in expenses if e.month == args.month]
    if args.category:
        expenses = [e for e in expenses if e.category == args.category]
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
    expenses = storage.load(args.file)
    if args.by_category:
        if args.month:
            expenses = [e for e in expenses if e.month == args.month]
        print(report.render_by_category(expenses))
    else:
        print(report.render_monthly(expenses))
    return 0


COMMANDS = {"add": cmd_add, "list": cmd_list, "delete": cmd_delete, "report": cmd_report}


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return COMMANDS[args.command](args)
