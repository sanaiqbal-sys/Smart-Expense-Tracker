import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from main import (
    calculate_total,
    calculate_average,
    highest_expense,
    find_expense
)


sample_expenses = [
    {
        "id": 1,
        "title": "Lunch",
        "amount": 150.0,
        "category": "Food",
        "date": "2026-12-01",
        "description": ""
    },
    {
        "id": 2,
        "title": "Bus",
        "amount": 50.0,
        "category": "Travel",
        "date": "2026-12-02",
        "description": ""
    },
    {
        "id": 3,
        "title": "Books",
        "amount": 300.0,
        "category": "Education",
        "date": "2026-12-03",
        "description": ""
    }
]


def test_calculate_total():
    assert calculate_total(sample_expenses) == 500.0


def test_calculate_average():
    assert calculate_average(sample_expenses) == round(500 / 3, 2)


def test_highest_expense():
    result = highest_expense(sample_expenses)

    assert result["title"] == "Books"
    assert result["amount"] == 300.0


def test_find_expense():
    result = find_expense(sample_expenses, 2)

    assert result is not None
    assert result["title"] == "Bus"


def test_find_missing_expense():
    result = find_expense(sample_expenses, 99)

    assert result is None


def test_empty_expenses():
    assert calculate_total([]) == 0
    assert calculate_average([]) == 0
    assert highest_expense([]) is None
