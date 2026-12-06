"""
Pipeline Orchestrator for AI & Tech Daily Radar (v6.0 Crash Armor + Ultimate Platform).
Coordinates multi-source data acquisition (HackerNews, GitHub Trending, Hugging Face, ArXiv),
synthesizes AI Executive Briefings with Gemini Flash, runs the Hybrid Masterclass Concept Engine,
records 30-day operational health telemetry, and updates reports, README, and GitHub Pages portal data.
"""

from datetime import datetime
import sys
import time

from src.collectors.arxiv import ArxivCollector
from src.collectors.github_trending import GithubTrendingCollector
from src.collectors.hackernews import HackerNewsCollector
from src.collectors.huggingface import HuggingFaceCollector
from src.generators.concept_generator import ConceptGenerator
from src.generators.readme_updater import ReadmeUpdater
from src.generators.report_generator import ReportGenerator
from src.logging_config import logger
from src.models import LearningBundle, PipelineReportResult, SourceStatus
from src.processors.ai_summarizer import AiSummarizer
from src.processors.concept_engine import ConceptEngine
from src.processors.gemini_client import GeminiClient
from src.processors.health_tracker import HealthTracker


class PipelineExecutionError(Exception):
    """Raised when the pipeline fails critical validation or execution steps."""
    pass


class RadarPipeline:
    """Master orchestrator for the 25-trend AI & Tech Daily Radar + Knowledge Engine pipeline."""

    def __init__(
        self,
        hn_collector: HackerNewsCollector | None = None,
        github_collector: GithubTrendingCollector | None = None,
        hf_collector: HuggingFaceCollector | None = None,
        arxiv_collector: ArxivCollector | None = None,
        ai_summarizer: AiSummarizer | None = None,
        concept_engine: ConceptEngine | None = None,
        concept_generator: ConceptGenerator | None = None,
        report_generator: ReportGenerator | None = None,
        readme_updater: ReadmeUpdater | None = None,
        health_tracker: HealthTracker | None = None
    ):
        self.shared_gemini = GeminiClient()
        self.hn_collector = hn_collector or HackerNewsCollector()
        self.github_collector = github_collector or GithubTrendingCollector()
        self.hf_collector = hf_collector or HuggingFaceCollector()
        self.arxiv_collector = arxiv_collector or ArxivCollector()
        self.ai_summarizer = ai_summarizer or AiSummarizer(client=self.shared_gemini)
        self.concept_engine = concept_engine or ConceptEngine(gemini_client=self.shared_gemini)
        self.concept_generator = concept_generator or ConceptGenerator()
        self.report_generator = report_generator or ReportGenerator()
        self.readme_updater = readme_updater or ReadmeUpdater()
        self.health_tracker = health_tracker or HealthTracker()

    def _active_gemini_model(self) -> str:
        """Returns the most recently used Gemini model across shared or custom clients."""
        for obj in (self.concept_engine, self.ai_summarizer):
            client = getattr(obj, "client", None)
            model = getattr(client, "last_model_used", "") if client else ""
            if model:
                return model
        return self.shared_gemini.last_model_used or ""

    def run_concept_only(
        self,
        custom_topic: str | None = None,
        date_str: str | None = None,
        mode: str = "concept_only"
    ) -> LearningBundle:
        """
        Executes only the AI Concept Learning Engine ('Bunu Öğret' / Issue Bot mode)
        without querying daily news collectors. Records telemetry into HealthTracker.
        """
        t0 = time.monotonic()
        today = date_str or datetime.now().strftime("%Y-%m-%d")
        logger.info(
            f"========== Starting On-Demand Concept Learning Mode ({mode}): {today} "
            f"(topic={custom_topic or 'auto-queue'}) =========="
        )
        errors: list[str] = []
        try:
            bundle = self.concept_engine.run_learning_cycle(
                date_str=today,
                custom_topic=custom_topic,
                include_glossary=False
            )
            if bundle.concept:
                concept_path = self.concept_generator.publish_all(
                    index_data=self.concept_engine.load_index(),
                    glossary_terms=self.concept_engine.load_glossary(),
                    queue=self.concept_engine.load_queue(),
                    latest_guide=bundle.concept,
                    date_str=today
                )
                bundle.concept_file = concept_path
                logger.info(f"On-demand concept '{bundle.concept.title}' published successfully.")
            else:
                msg = "On-demand concept learning produced no guide (Gemini unavailable or empty queue)."
                logger.warning(msg)
                errors.append(msg)
        except Exception as e:
            logger.error(f"On-demand concept learning error: {e}")
            errors.append(str(e))
            bundle = LearningBundle(status=SourceStatus.FAILED)

        duration = time.monotonic() - t0
        overall = "HEALTHY" if bundle.concept else "DEGRADED"
        self.health_tracker.record_run(
            mode=mode,
            overall_status=overall,
            duration_sec=duration,
            sources={
                "concept_engine": {
                    "status": bundle.status.value,
                    "count": 1 if bundle.concept else 0
                }
            },
            gemini_model=self._active_gemini_model(),
            errors=errors,
            date_str=today,
            note=bundle.concept.title if bundle.concept else (custom_topic or "")
        )
        return bundle

    def run(
        self,
        date_str: str | None = None,
        exit_on_critical_failure: bool = False,
        custom_topic: str | None = None
    ) -> PipelineReportResult:
        """
        Executes end-to-end 25-trend radar data pipeline with AI executive synthesis,
        Hybrid Masterclass Concept Learning Engine, and HealthTracker telemetry.
        """
        t0 = time.monotonic()
        today = date_str or datetime.now().strftime("%Y-%m-%d")
        logger.info(f"========== Starting AI & Tech Daily Radar Pipeline: {today} ==========")

        result = PipelineReportResult(date_str=today)

        # 1. Collect HackerNews
        try:
            result.hn_items = self.hn_collector.collect()
            result.hn_status = self.hn_collector.status
        except Exception as e:
            logger.error(f"HackerNews collection error: {e}")
            result.hn_status = SourceStatus.FAILED
            result.errors.append(f"HackerNews Error: {e}")

        # 2. Collect GitHub Trending
        try:
            result.github_items = self.github_collector.collect()
            result.github_status = self.github_collector.status
        except Exception as e:
            logger.error(f"GitHub collection error: {e}")
            result.github_status = SourceStatus.FAILED
            result.errors.append(f"GitHub Error: {e}")

        # 3. Collect Hugging Face Daily Papers
        try:
            result.huggingface_items = self.hf_collector.collect()
            result.huggingface_status = self.hf_collector.status
        except Exception as e:
            logger.error(f"Hugging Face collection error: {e}")
            result.huggingface_status = SourceStatus.FAILED
            result.errors.append(f"Hugging Face Error: {e}")

        # 4. Collect ArXiv
        try:
            result.arxiv_items = self.arxiv_collector.collect()
            result.arxiv_status = self.arxiv_collector.status
        except Exception as e:
            logger.error(f"ArXiv collection error: {e}")
            result.arxiv_status = SourceStatus.FAILED
            result.errors.append(f"ArXiv Error: {e}")

        # 5. Critical Data Validation: Prevent committing empty/corrupt data
        if result.total_items_count == 0:
            err_msg = (
                "CRITICAL PIPELINE FAILURE: All 4 data sources yielded 0 valid items. "
                "Aborting report generation to prevent committing empty data."
            )
            logger.critical(err_msg)
            result.errors.append(err_msg)
            self.health_tracker.record_run(
                mode="full_daily",
                overall_status="OUTAGE",
                duration_sec=time.monotonic() - t0,
                sources={
                    "hackernews": {"status": result.hn_status.value, "count": 0},
                    "github": {"status": result.github_status.value, "count": 0},
                    "huggingface": {"status": result.huggingface_status.value, "count": 0},
                    "arxiv": {"status": result.arxiv_status.value, "count": 0}
                },
                errors=result.errors,
                date_str=today,
                note="All 4 data sources returned 0 items"
            )
            if exit_on_critical_failure:
                sys.exit(1)
            raise PipelineExecutionError(err_msg)

        # 6. Generate Gemini AI Executive Briefing (3 thematic bullets)
        try:
            briefing = self.ai_summarizer.synthesize(
                hn_items=result.hn_items,
                github_items=result.github_items,
                hf_items=result.huggingface_items,
                arxiv_items=result.arxiv_items
            )
            result.executive_briefing = briefing
            result.ai_summary_status = SourceStatus.SUCCESS if briefing.generated_by_ai else SourceStatus.DEGRADED
        except Exception as e:
            logger.warning(f"AI summarization issue: {e}")
            result.executive_briefing = self.ai_summarizer._create_fallback_briefing("AI servisi geçici olarak yanıt vermedi")
            result.ai_summary_status = SourceStatus.FAILED
            result.errors.append(f"AI Summarizer Error: {e}")

        # 6.5 Run Hybrid AI Concept Learning Engine (1 Masterclass Guide + 2 Mini Sözlük Terms — non-fatal!)
        try:
            learning_bundle = self.concept_engine.run_learning_cycle(
                date_str=today,
                hn_items=result.hn_items,
                github_items=result.github_items,
                hf_items=result.huggingface_items,
                arxiv_items=result.arxiv_items,
                custom_topic=custom_topic,
                include_glossary=True
            )
            if learning_bundle.concept or learning_bundle.glossary_terms:
                concept_path = self.concept_generator.publish_all(
                    index_data=self.concept_engine.load_index(),
                    glossary_terms=self.concept_engine.load_glossary(),
                    queue=self.concept_engine.load_queue(),
                    latest_guide=learning_bundle.concept,
                    date_str=today
                )
                learning_bundle.concept_file = concept_path
            result.learning_bundle = learning_bundle
        except Exception as e:
            logger.warning(f"AI Concept Learning Engine encountered a non-fatal error: {e}")
            result.learning_bundle = LearningBundle(status=SourceStatus.FAILED)

        # 6.8 Sync daily 25-trend radar snapshot for GitHub Pages 'Günün Radarı' tab (non-fatal)
        try:
            self.concept_generator.sync_latest_radar_data(
                date_str=today,
                hn_items=result.hn_items,
                github_items=result.github_items,
                hf_items=result.huggingface_items,
                arxiv_items=result.arxiv_items,
                briefing=result.executive_briefing,
                learning_bundle=result.learning_bundle
            )
        except Exception as e:
            logger.warning(f"Could not sync latest_radar.json for web portal: {e}")

        # 7. Generate Daily Report
        try:
            report_file = self.report_generator.write_report(
                date_str=today,
                hn_items=result.hn_items,
                github_items=result.github_items,
                hf_items=result.huggingface_items,
                arxiv_items=result.arxiv_items,
                briefing=result.executive_briefing,
                hn_status=result.hn_status,
                github_status=result.github_status,
                hf_status=result.huggingface_status,
                arxiv_status=result.arxiv_status,
                learning_bundle=result.learning_bundle
            )
            result.report_file = report_file
        except Exception as e:
            err_msg = f"Failed to write daily markdown report: {e}"
            logger.error(err_msg)
            result.errors.append(err_msg)
            if exit_on_critical_failure:
                sys.exit(1)
            raise PipelineExecutionError(err_msg) from e

        # 8. Update README.md (non-fatal if daily report is already written)
        try:
            readme_ok = self.readme_updater.update(
                date_str=today,
                hn_items=result.hn_items,
                github_items=result.github_items,
                hf_items=result.huggingface_items,
                arxiv_items=result.arxiv_items,
                briefing=result.executive_briefing,
                hn_status=result.hn_status,
                github_status=result.github_status,
                hf_status=result.huggingface_status,
                arxiv_status=result.arxiv_status,
                learning_bundle=result.learning_bundle
            )
            result.readme_updated = readme_ok
        except Exception as e:
            err_msg = f"Failed to update README.md: {e}"
            logger.error(err_msg)
            result.errors.append(err_msg)
            result.readme_updated = False

        # 9. Record Health Telemetry (non-fatal)
        lb = result.learning_bundle
        concept_count = (1 if lb and lb.concept else 0) + (len(lb.glossary_terms) if lb else 0)
        concept_status = lb.status.value if lb else SourceStatus.SKIPPED.value
        overall_health = "HEALTHY" if (result.is_healthy and concept_status != "FAILED") else "DEGRADED"
        self.health_tracker.record_run(
            mode="full_daily",
            overall_status=overall_health,
            duration_sec=time.monotonic() - t0,
            sources={
                "hackernews": {"status": result.hn_status.value, "count": len(result.hn_items)},
                "github": {"status": result.github_status.value, "count": len(result.github_items)},
                "huggingface": {"status": result.huggingface_status.value, "count": len(result.huggingface_items)},
                "arxiv": {"status": result.arxiv_status.value, "count": len(result.arxiv_items)},
                "briefing": {"status": result.ai_summary_status.value, "count": 1 if result.executive_briefing else 0},
                "concept_engine": {"status": concept_status, "count": concept_count}
            },
            gemini_model=self._active_gemini_model(),
            errors=result.errors,
            date_str=today,
            note=lb.concept.title if lb and lb.concept else ""
        )

        logger.info(
            f"========== Pipeline Finished [{overall_health}] "
            f"(Total Trends: {result.total_items_count}) =========="
        )
        return result
