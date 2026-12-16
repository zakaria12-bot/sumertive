"""Helper functions."""
from datetime import date

from dateutil import parser as dates
from rich.console import Console
from rich.table import Table

console = Console()


def parse_date(text):
    """Turn text such as '20 Dec 2026' into 2026-12-20."""
    if not text:
        return ""
    try:
        return date.fromisoformat(text).isoformat()
    except ValueError:
        return dates.parse(text, dayfirst=True).date().isoformat()


def show(headings, rows):
    """Print rows as a table."""
    if not rows:
        console.print("Nothing found.")
        return
    table = Table(*headings)
    for row in rows:
        table.add_row(*map(str, row))
    console.print(table)
