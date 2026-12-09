from services.cost_tracker import CostTracker

def test_record_and_summary(tmp_path):
    tracker = CostTracker(tmp_path / "usage.json")
    tracker.record("req-1", "text", {
        "input_tokens": 100,
        "output_tokens": 20,
        "total_tokens": 120,
    })
    summary = tracker.get_summary()
    assert summary["input_tokens"] == 100
    assert summary["output_tokens"] == 20
    assert summary["total_tokens"] == 120
