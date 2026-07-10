"""
main.py
-------
Command-line interface for the Expense Tracker.

Examples:
    python main.py add --date 2026-07-10 --category food --amount 250 --desc "Lunch with friends"
    python main.py list
    python main.py list --category food
    python main.py delete 3
    python main.py summary
    python main.py plot
    python main.py budget set --category food --limit 5000
    python main.py budget check
"""

import argparse
import sys
from datetime import date

import database
import analytics
from models import Expense, ValidationError

from rich.console import Console
from rich.table import Table

console = Console()


def cmd_add(args):
    try:
        expense = Expense(
            date=args.date or date.today().isoformat(),
            category=args.category,
            amount=args.amount,
            description=args.desc or "",
            payment_method=args.method,
        )
    except ValidationError as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)

    new_id = database.add_expense(**expense.to_dict())
    console.print(f"[green]✔ Added expense #{new_id}[/green]: {expense.category} - {expense.amount}")


def cmd_list(args):
    expenses = database.get_all_expenses()
    if args.category:
        expenses = [e for e in expenses if e["category"] == args.category.lower()]

    if not expenses:
        console.print("[yellow]No expenses found.[/yellow]")
        return

    table = Table(title="Expenses")
    for col in ["ID", "Date", "Category", "Amount", "Description", "Payment"]:
        table.add_column(col)

    for e in expenses:
        table.add_row(
            str(e["id"]), e["date"], e["category"],
            f"{e['amount']:.2f}", e["description"] or "-", e["payment_method"],
        )
    console.print(table)


def cmd_delete(args):
    success = database.delete_expense(args.id)
    if success:
        console.print(f"[green]✔ Deleted expense #{args.id}[/green]")
    else:
        console.print(f"[red]No expense found with id {args.id}[/red]")


def cmd_summary(args):
    df = analytics.to_dataframe(database.get_all_expenses())
    if df.empty:
        console.print("[yellow]No data yet — add some expenses first.[/yellow]")
        return

    console.print("\n[bold underline]Category Breakdown[/bold underline]")
    for cat, total in analytics.category_breakdown(df).items():
        console.print(f"  {cat:<15} {total:>10.2f}")

    console.print("\n[bold underline]Monthly Summary[/bold underline]")
    monthly = analytics.monthly_summary(df)
    for month, row in monthly.iterrows():
        console.print(f"  {month:<10} total={row['total']:>10.2f}  cumulative={row['cumulative']:>10.2f}")

    console.print("\n[bold underline]Top 5 Expenses[/bold underline]")
    for _, row in analytics.top_expenses(df).iterrows():
        console.print(f"  {row['date'].date()}  {row['category']:<12} {row['amount']:>8.2f}  {row['description']}")


def cmd_plot(args):
    df = analytics.to_dataframe(database.get_all_expenses())
    if df.empty:
        console.print("[yellow]No data yet — add some expenses first.[/yellow]")
        return

    pie_path = analytics.plot_category_pie(df)
    trend_path = analytics.plot_monthly_trend(df)
    console.print(f"[green]✔ Saved:[/green] {pie_path}")
    console.print(f"[green]✔ Saved:[/green] {trend_path}")


def cmd_budget_set(args):
    database.set_budget(args.category.lower(), args.limit)
    console.print(f"[green]✔ Budget set:[/green] {args.category} → {args.limit}")


def cmd_budget_check(args):
    df = analytics.to_dataframe(database.get_all_expenses())
    budgets = database.get_all_budgets()
    if not budgets:
        console.print("[yellow]No budgets set. Use 'budget set' first.[/yellow]")
        return

    alerts = analytics.check_budget_alerts(df, budgets)
    if not alerts:
        console.print("[green]✔ All categories within budget.[/green]")
    else:
        for alert in alerts:
            console.print(alert)


def build_parser():
    parser = argparse.ArgumentParser(description="Personal Expense Tracker")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_add = subparsers.add_parser("add", help="Add a new expense")
    p_add.add_argument("--date", help="YYYY-MM-DD (defaults to today)")
    p_add.add_argument("--category", required=True)
    p_add.add_argument("--amount", type=float, required=True)
    p_add.add_argument("--desc", help="Description")
    p_add.add_argument("--method", default="cash", help="Payment method")
    p_add.set_defaults(func=cmd_add)

    p_list = subparsers.add_parser("list", help="List expenses")
    p_list.add_argument("--category", help="Filter by category")
    p_list.set_defaults(func=cmd_list)

    p_delete = subparsers.add_parser("delete", help="Delete an expense by ID")
    p_delete.add_argument("id", type=int)
    p_delete.set_defaults(func=cmd_delete)

    p_summary = subparsers.add_parser("summary", help="Show spending summary")
    p_summary.set_defaults(func=cmd_summary)

    p_plot = subparsers.add_parser("plot", help="Generate charts (saved to charts/)")
    p_plot.set_defaults(func=cmd_plot)

    p_budget = subparsers.add_parser("budget", help="Manage budgets")
    budget_sub = p_budget.add_subparsers(dest="budget_command", required=True)

    p_budget_set = budget_sub.add_parser("set", help="Set a monthly budget for a category")
    p_budget_set.add_argument("--category", required=True)
    p_budget_set.add_argument("--limit", type=float, required=True)
    p_budget_set.set_defaults(func=cmd_budget_set)

    p_budget_check = budget_sub.add_parser("check", help="Check current spending against budgets")
    p_budget_check.set_defaults(func=cmd_budget_check)

    return parser


def main():
    database.init_db()
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
