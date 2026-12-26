import re
from decimal import Decimal


def validate_row(row, line):
    for field in ("employee", "category", "amount"):
        if not (row.get(field) or "").strip():
            raise ValueError(f"Line {line}: missing {field}")

    amount = row["amount"].strip()
    if not re.fullmatch(r"[0-9]+(?:[.][0-9]{1,2})?", amount):
        raise ValueError(f"Line {line}: invalid amount {amount!r}")

    return row["category"].strip(), Decimal(amount)