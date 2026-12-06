"""Summaries of the ledger."""
from collections import defaultdict

from ledger.models import Expense
from ledger.money import format_cents


def monthly_totals(expenses: list[Expense]) -> list[tuple[str, int]]:
    """(YYYY-MM, total cents) for each month with expenses, oldest first."""
    totals: dict[str, int] = defaultdict(int)
    for e in expenses:
        totals[e.month] += e.amount_cents
    return sorted(totals.items())


def render_monthly(expenses: list[Expense]) -> str:
    """One line per month, then a TOTAL line. Empty ledger: 'No expenses.'"""
    rows = monthly_totals(expenses)
    if not rows:
        return "No expenses."
    lines = [f"{month:<10}{format_cents(total):>12}" for month, total in rows]
    lines.append(f"{'TOTAL':<10}{format_cents(sum(t for _, t in rows)):>12}")
    return "\n".join(lines)


def category_totals(expenses: list[Expense]) -> list[tuple[str, int]]:
    """(category, total cents), largest total first, ties by name."""
    totals: dict[str, int] = defaultdict(int)
    for e in expenses:
        totals[e.category] += e.amount_cents
    return sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))


def render_by_category(expenses: list[Expense]) -> str:
    """One line per category, then a TOTAL line. Nothing to count: 'No expenses.'"""
    rows = category_totals(expenses)
    if not rows:
        return "No expenses."
    lines = [f"{name:<20}{format_cents(total):>12}" for name, total in rows]
    lines.append(f"{'TOTAL':<20}{format_cents(sum(t for _, t in rows)):>12}")
    return "\n".join(lines)
