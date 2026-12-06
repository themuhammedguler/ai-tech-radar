#!/usr/bin/env python3
"""
AI & Tech Daily Radar - On-Demand Concept Learner CLI ('Bunu Öğret' / Issue Bot)
Usage:
    python src/learn.py "Energy-Based Models (EBM)"
    python src/learn.py "Model Context Protocol (MCP)" --output-json /tmp/learn_result.json
    python src/learn.py --from-queue
"""

import argparse
import os
from pathlib import Path
import re
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import GITHUB_PAGES_URL
from src.logging_config import logger
from src.pipeline import RadarPipeline
from src.utils.file_io import write_json_atomic


def clean_topic_title(raw: str | None) -> str | None:
    """Strips optional Issue/CLI prefixes like '[Learn]', '[Öğren]', 'Learn:' cleanly."""
    if not raw:
        return None
    cleaned = re.sub(r"^\s*(?:\[(?:learn|öğren|ogren|concept)\]\s*|(?:learn|öğren|ogren)\s*:\s*)", "", raw, flags=re.IGNORECASE)
    cleaned = " ".join(cleaned.split()).strip()
    return cleaned or None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="On-demand AI engineering concept Masterclass generator ('Bunu Öğret')."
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
    parser.add_argument(
        "--mode",
        default="concept_only",
        choices=["concept_only", "issue_bot"],
        help="Execution mode label recorded in health.json."
    )
    parser.add_argument(
        "--output-json",
        default=None,
        help="Optional path to write structured JSON summary for automation/Issue Bot replies."
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with status 1 if Gemini API is temporarily unavailable."
    )
    args = parser.parse_args()

    topic = clean_topic_title(args.topic)
    if not topic and not args.from_queue:
        topic = clean_topic_title(os.getenv("CUSTOM_TOPIC"))

    pipeline = RadarPipeline()
    bundle = pipeline.run_concept_only(custom_topic=topic, mode=args.mode)

    if bundle.concept:
        c = bundle.concept
        payload = {
            "success": True,
            "title": c.title,
            "slug": c.slug,
            "category": c.category,
            "difficulty": c.difficulty,
            "one_liner": c.one_liner,
            "concept_file": f"concepts/{c.slug}.md",
            "portal_url": f"{GITHUB_PAGES_URL}#concept={c.slug}",
            "github_url": f"https://github.com/themuhammedguler/ai-tech-radar/blob/main/concepts/{c.slug}.md",
            "components_count": len(c.core_components),
            "quiz_count": len(c.quiz)
        }
        if args.output_json:
            write_json_atomic(Path(args.output_json), payload)
        logger.info(f"Masterclass concept ready: {c.title} -> {bundle.concept_file}")
        sys.exit(0)

    fail_payload = {
        "success": False,
        "requested_topic": topic or "auto-queue",
        "reason": "Gemini API geçici olarak yanıt vermedi veya öğrenme kuyruğu boş."
    }
    if args.output_json:
        write_json_atomic(Path(args.output_json), fail_payload)

    logger.warning("Concept generation did not produce a guide (recorded in health.json).")
    sys.exit(1 if args.strict else 0)


if __name__ == "__main__":
    main()
