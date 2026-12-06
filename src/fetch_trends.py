#!/usr/bin/env python3
"""
AI & Tech Daily Radar - CLI Entrypoint (v6.0 Smart Streak Protection).
Autonomous data pipeline runner invoked by GitHub Actions and local developers.
External API outages are recorded in health.json without writing corrupt/empty reports
and without breaking the GitHub Actions streak unless `--strict` is explicitly passed.
"""

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.logging_config import logger
from src.pipeline import RadarPipeline, PipelineExecutionError


def main() -> None:
    """CLI execution entrypoint."""
    parser = argparse.ArgumentParser(description="Run AI & Tech Daily Radar pipeline.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 even on transient external API outages."
    )
    args = parser.parse_args()

    custom_topic = (os.getenv("CUSTOM_TOPIC") or "").strip() or None
    strict_mode = args.strict or (os.getenv("STRICT_CI") == "1")

    try:
        pipeline = RadarPipeline()
        result = pipeline.run(exit_on_critical_failure=False, custom_topic=custom_topic)
        if not result.is_healthy:
            logger.warning(
                f"Pipeline completed with degraded sources: {result.errors}"
            )
        sys.exit(0)
    except PipelineExecutionError as e:
        logger.critical(f"External outage or critical pipeline abort (no empty report committed): {e}")
        sys.exit(1 if strict_mode else 0)
    except Exception as e:
        logger.critical(f"Unexpected fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
