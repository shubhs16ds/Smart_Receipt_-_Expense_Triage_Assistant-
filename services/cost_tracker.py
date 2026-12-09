import json
from datetime import datetime, timezone
from config.settings import USAGE_JSON_PATH
from config.pricing import estimate_cost_usd

class CostTracker:
    def __init__(self, path=USAGE_JSON_PATH):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def read_all(self) -> list[dict]:
        if not self.path.exists():
            return []
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []

    def record(self, request_id: str, request_type: str, usage: dict) -> dict:
        input_tokens = int(usage.get("input_tokens", 0) or 0)
        output_tokens = int(usage.get("output_tokens", 0) or 0)
        total_tokens = int(usage.get("total_tokens", input_tokens + output_tokens) or 0)
        entry = {
            "request_id": request_id,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "request_type": request_type,
            "model": __import__("config.settings", fromlist=["GROQ_MODEL"]).GROQ_MODEL,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "estimated_cost_usd": estimate_cost_usd(input_tokens, output_tokens),
        }
        records = self.read_all()
        records.append(entry)
        self.path.write_text(json.dumps(records, indent=2), encoding="utf-8")
        return entry

    def get_summary(self) -> dict:
        records = self.read_all()
        return {
            "input_tokens": sum(int(r.get("input_tokens", 0)) for r in records),
            "output_tokens": sum(int(r.get("output_tokens", 0)) for r in records),
            "total_tokens": sum(int(r.get("total_tokens", 0)) for r in records),
            "estimated_cost_usd": round(sum(float(r.get("estimated_cost_usd", 0)) for r in records), 10),
        }
