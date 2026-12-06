"""
Unit tests for HealthTracker (v6.0 Observability & 30-day Uptime).
"""

import json
from src.processors.health_tracker import HealthTracker


def test_health_tracker_records_and_syncs_docs(tmp_path):
    health_file = tmp_path / "data" / "health.json"
    docs_data = tmp_path / "docs" / "data"

    tracker = HealthTracker(health_path=health_file, docs_data_dir=docs_data, history_limit=3)

    tracker.record_run(
        mode="full_daily",
        overall_status="HEALTHY",
        duration_sec=12.4,
        sources={"hackernews": {"status": "SUCCESS", "count": 10}},
        gemini_model="gemini-3.5-flash",
        date_str="2026-12-04"
    )
    tracker.record_run(
        mode="full_daily",
        overall_status="OUTAGE",
        duration_sec=5.1,
        sources={"hackernews": {"status": "FAILED", "count": 0}},
        errors=["Network down"],
        date_str="2026-12-05"
    )
    tracker.record_run(
        mode="concept_only",
        overall_status="HEALTHY",
        duration_sec=22.8,
        sources={"concept_engine": {"status": "SUCCESS", "count": 1}},
        gemini_model="gemini-3.5-flash",
        date_str="2026-12-06",
        note="Energy-Based Models (EBM)"
    )
    # 4th run should evict oldest (history_limit=3)
    state = tracker.record_run(
        mode="issue_bot",
        overall_status="DEGRADED",
        duration_sec=8.0,
        sources={"concept_engine": {"status": "DEGRADED", "count": 0}},
        date_str="2026-12-06"
    )

    assert state["total_runs_recorded"] == 3
    assert len(state["runs"]) == 3
    # Last 3 runs: DEGRADED, HEALTHY, OUTAGE -> 2/3 = 66.7%
    assert state["uptime_30d_pct"] == 66.7

    synced = json.loads((docs_data / "health.json").read_text(encoding="utf-8"))
    assert synced["total_runs_recorded"] == 3
    assert synced["runs"][0]["mode"] == "issue_bot"
