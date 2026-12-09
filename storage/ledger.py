import csv
import io
import json
from pathlib import Path
from threading import RLock
from config.settings import EXPENSES_JSON_PATH, EXPENSES_CSV_PATH

_LOCK = RLock()

class ExpenseLedger:
    def __init__(self, json_path=EXPENSES_JSON_PATH, csv_path=EXPENSES_CSV_PATH):
        self.json_path = Path(json_path)
        self.csv_path = Path(csv_path)
        self.json_path.parent.mkdir(parents=True, exist_ok=True)

    def read_all(self) -> list[dict]:
        with _LOCK:
            if not self.json_path.exists():
                return []
            try:
                data = json.loads(self.json_path.read_text(encoding="utf-8"))
                return data if isinstance(data, list) else []
            except json.JSONDecodeError:
                raise RuntimeError(f"Ledger JSON is invalid: {self.json_path}")

    def append(self, record: dict) -> dict:
        with _LOCK:
            records = self.read_all()
            records.append(record)
            self.json_path.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
            self._write_csv(records)
            return record

    def _write_csv(self, records: list[dict]) -> None:
        if not records:
            self.csv_path.write_text("", encoding="utf-8")
            return
        fieldnames = list(dict.fromkeys(key for row in records for key in row.keys()))
        with self.csv_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(records)

    def export_csv_bytes(self) -> bytes:
        records = self.read_all()
        if not records:
            return b""
        output = io.StringIO()
        fieldnames = list(dict.fromkeys(key for row in records for key in row.keys()))
        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)
        return output.getvalue().encode("utf-8-sig")
