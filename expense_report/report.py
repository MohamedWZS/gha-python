import csv
from collections import defaultdict
from decimal import Decimal

from .validator import validate_row


def generate_report(path):
    totals = defaultdict(Decimal)
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        missing = {"employee", "category", "amount"}.difference(reader.fieldnames or [])
        if missing:
            raise ValueError("Missing columns: " + ", ".join(sorted(missing)))

        for row in reader:
            category, amount = validate_row(row, reader.line_num)
            totals[category] += amount

    return {
        "total_expenses": float(sum(totals.values())),
        "expenses_by_category": {key: float(value) for key, value in totals.items()},
    }