#!/usr/bin/env python3
"""
AI & Tech Daily Radar - On-Demand Concept Learner CLI ('Bunu Öğret')
Usage:
    python src/learn.py "Energy-Based Models (EBM)"
    python src/learn.py "Model Context Protocol (MCP)"
    python src/learn.py --from-queue
"""

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.logging_config import logger
from src.pipeline import RadarPipeline


def main() -> None:
    parser = argparse.ArgumentParser(
        description="On-demand AI engineering concept deep-dive generator ('Bunu Öğret')."
    )
    parser.add_argument(
        "topic",
        nargs="?",
        default=None,
        help="Specific AI concept to learn (e.g. 'Energy-Based Models' or 'Agent Harness')."
    )
    parser.add_argument(
        "--from-queue",
        action="store_true",
        help="Pick the next highest-priority uncovered topic from data/topic_queue.json."
    )
    args = parser.parse_args()

    topic = args.topic
    if not topic and not args.from_queue:
        env_topic = (os.getenv("CUSTOM_TOPIC") or "").strip()
        topic = env_topic or None

    pipeline = RadarPipeline()
    bundle = pipeline.run_concept_only(custom_topic=topic)

    if bundle.concept:
        logger.info(f"Concept ready: {bundle.concept.title} -> {bundle.concept_file}")
        sys.exit(0)

    logger.error("Failed to generate concept guide. Ensure GEMINI_API_KEY is set and valid.")
    sys.exit(1)


if __name__ == "__main__":
    main()
