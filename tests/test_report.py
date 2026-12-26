from pathlib import Path

import pytest

from expense_report.report import generate_report

DATA = Path(__file__).resolve().parents[1] / "data"


def test_january():
    assert generate_report(DATA / "january.csv") == {
        "total_expenses": 1100,
        "expenses_by_category": {"Travel": 800, "Food": 100, "Equipment": 200},
    }


def test_missing_column(tmp_path):
    source = tmp_path / "expenses.csv"
    source.write_text("employee,category\nSara,Food\n")
    with pytest.raises(ValueError, match="Missing columns: amount"):
        generate_report(source)