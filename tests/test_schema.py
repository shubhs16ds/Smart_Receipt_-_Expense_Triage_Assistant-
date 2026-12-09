import pytest
from pydantic import ValidationError
from schemas.expense_schema import ExpenseData

def test_valid_expense():
    item = ExpenseData(amount=12.5, currency="inr", expense_date="2026-12-04")
    assert item.currency == "INR"
    assert item.amount == 12.5

def test_reject_non_positive_amount():
    with pytest.raises(ValidationError):
        ExpenseData(amount=0, currency="INR")

def test_reject_invalid_date():
    with pytest.raises(ValidationError):
        ExpenseData(amount=10, currency="INR", expense_date="2026-99-99")
