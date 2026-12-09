from schemas.expense_schema import ExpenseData
from services.llm_service import extract_structured_expense
from tools.log_expense import log_expense
from tools.convert_currency import convert_currency

def extract_expense_from_text(text: str):
    return extract_structured_expense(
        user_text=text,
        source="text_description",
    )

def process_expense_request(
    action: str,
    expense: ExpenseData | None = None,
    ledger=None,
    amount: float | None = None,
    from_currency: str | None = None,
    to_currency: str | None = None,
    exchange_rate: float | None = None,
):
    """Controlled local tool dispatcher; only explicitly allowed actions execute."""
    if action == "log_expense":
        if expense is None:
            raise ValueError("Expense data is required to log an expense.")
        record = log_expense(expense.model_dump(mode="json"), ledger=ledger)
        return {"status": "success", "message": "Expense successfully processed and saved.", "record": record}
    if action == "convert_currency":
        if None in (amount, from_currency, to_currency, exchange_rate):
            raise ValueError("Amount, currencies, and exchange rate are required.")
        return convert_currency(amount, from_currency, to_currency, exchange_rate)
    raise ValueError(f"Unsupported local action: {action}")
