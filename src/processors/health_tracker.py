"""
Pipeline Health & Observability Tracker (v6.0).
Maintains a rolling 30-run history in `data/health.json` and syncs it to
`docs/data/health.json` for transparent uptime & per-source monitoring in the web portal.
"""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from src.config import DOCS_DATA_DIR, HEALTH_HISTORY_LIMIT, HEALTH_PATH
from src.logging_config import logger
from src.utils.file_io import read_json_safe, write_json_atomic


class HealthTracker:
    """Records rolling operational metrics for daily radar and concept learning runs."""

    def __init__(
        self,
        health_path: Path = HEALTH_PATH,
        docs_data_dir: Path = DOCS_DATA_DIR,
        history_limit: int = HEALTH_HISTORY_LIMIT
    ):
        self.health_path = health_path
        self.docs_data_dir = docs_data_dir
        self.history_limit = history_limit

    def load(self) -> dict[str, Any]:
        """Loads existing health telemetry safely (backs up and resets if corrupted)."""
        default = {
            "updated_at": "",
            "uptime_30d_pct": 100.0,
            "total_runs_recorded": 0,
            "runs": []
        }
        data = read_json_safe(self.health_path, default=default, raise_on_corrupt=False)
        if not isinstance(data, dict) or not isinstance(data.get("runs"), list):
            return default
        return data

    def record_run(
        self,
        mode: str,
        overall_status: str,
        duration_sec: float,
        sources: dict[str, dict[str, Any]],
        gemini_model: str = "",
        errors: Optional[list[str]] = None,
        date_str: Optional[str] = None,
        note: str = ""
    ) -> dict[str, Any]:
        """Appends a new run record, recalculates 30-run uptime, and syncs to data/ and docs/data/."""
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        run_date = date_str or datetime.now(timezone.utc).strftime("%Y-%m-%d")

        state = self.load()
        runs: list[dict[str, Any]] = state.get("runs", [])

        entry = {
            "timestamp": now_iso,
            "date": run_date,
            "mode": mode,
            "overall_status": overall_status,  # "HEALTHY" | "DEGRADED" | "OUTAGE"
            "duration_sec": round(max(0.0, float(duration_sec)), 2),
            "gemini_model": gemini_model or "none",
            "sources": sources,
            "errors": list(errors or [])[:10],
            "note": note
        }

        runs.insert(0, entry)
        runs = runs[:self.history_limit]

        healthy_or_degraded = sum(1 for r in runs if r.get("overall_status") != "OUTAGE")
        uptime_pct = round((healthy_or_degraded / len(runs)) * 100.0, 1) if runs else 100.0

        updated = {
            "updated_at": now_iso,
            "uptime_30d_pct": uptime_pct,
            "total_runs_recorded": len(runs),
            "runs": runs
        }

        try:
            write_json_atomic(self.health_path, updated)
            write_json_atomic(self.docs_data_dir / "health.json", updated)
            logger.info(
                f"Health telemetry recorded [{overall_status}] ({entry['duration_sec']}s, uptime={uptime_pct}%)."
            )
        except Exception as e:
            logger.warning(f"Failed to persist health telemetry: {e}")

        return updated
