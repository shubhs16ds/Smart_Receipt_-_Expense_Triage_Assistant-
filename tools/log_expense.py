from datetime import datetime, timezone
from storage.ledger import ExpenseLedger

def log_expense(expense: dict, ledger: ExpenseLedger | None = None) -> dict:
    """Append a validated expense to the local ledger."""
    active_ledger = ledger or ExpenseLedger()
    record = dict(expense)
    record["created_at_utc"] = datetime.now(timezone.utc).isoformat()
    return active_ledger.append(record)
