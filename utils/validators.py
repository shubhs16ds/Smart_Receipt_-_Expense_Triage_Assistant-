from pydantic import ValidationError
from schemas.expense_schema import ExpenseData

def validate_expense(data: dict | ExpenseData) -> ExpenseData:
    if isinstance(data, ExpenseData):
        candidate = data
    else:
        candidate = ExpenseData.model_validate(data)
    if candidate.amount <= 0:
        raise ValueError("Expense amount must be greater than zero.")
    if candidate.expense_date is not None:
        # Pydantic validates the calendar date and ISO-compatible input.
        pass
    return candidate
