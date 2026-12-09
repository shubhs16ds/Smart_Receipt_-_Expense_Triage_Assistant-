import json
from storage.ledger import ExpenseLedger

def test_append_and_read(tmp_path):
    json_path = tmp_path / "expenses.json"
    csv_path = tmp_path / "expenses.csv"
    ledger = ExpenseLedger(json_path, csv_path)
    saved = ledger.append({"amount": 25, "currency": "INR"})
    assert saved["amount"] == 25
    assert len(ledger.read_all()) == 1
    assert json.loads(json_path.read_text())[0]["currency"] == "INR"
    assert csv_path.exists()
