import pytest

from expense_report.validator import validate_row


@pytest.mark.parametrize("amount", ["-10", "abc", "1.234", "NaN"])
def test_invalid_amount(amount):
    row = {"employee": "Sara", "category": "Travel", "amount": amount}
    with pytest.raises(ValueError, match="invalid amount"):
        validate_row(row, 2)


@pytest.mark.parametrize("field", ["employee", "category", "amount"])
def test_blank_field(field):
    row = {"employee": "Sara", "category": "Travel", "amount": "5.25"}
    row[field] = " "
    with pytest.raises(ValueError, match=f"missing {field}"):
        validate_row(row, 2)