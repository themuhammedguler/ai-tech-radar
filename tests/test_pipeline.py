"""
Integration tests for RadarPipeline orchestration and error escalation (v4.0).
"""

from unittest.mock import MagicMock
import pytest
from src.pipeline import RadarPipeline, PipelineExecutionError
from src.models import (
    ArxivPaper,
    ConceptGuide,
    ExecutiveBriefing,
    GithubRepoItem,
    HuggingFacePaperItem,
    LearningBundle,
    SourceStatus,
    TrendItem
)


def test_pipeline_runs_successfully(tmp_path):
    mock_hn = MagicMock()
    mock_hn.status = SourceStatus.SUCCESS
    mock_hn.collect.return_value = [
        TrendItem(
            title="Rust AI",
            url="https://github.com/rust-ai",
            hn_url="https://news.ycombinator.com/item?id=1",
            points=200,
            comments=50,
            category="🤖 AI / ML"
        )
    ]

    mock_github = MagicMock()
    mock_github.status = SourceStatus.SUCCESS
    mock_github.collect.return_value = [
        GithubRepoItem(
            name="cool/repo",
            url="https://github.com/cool/repo",
            description="desc",
            language="Rust",
            stars=500,
            forks=40
        )
    ]

    mock_hf = MagicMock()
    mock_hf.status = SourceStatus.SUCCESS
    mock_hf.collect.return_value = [
        HuggingFacePaperItem(
            title="HF Model",
            url="https://huggingface.co/papers/1",
            authors="Author",
            upvotes=25,
            num_comments=5,
            summary="HF summary",
            published_date="2026-11-13"
        )
    ]

    mock_arxiv = MagicMock()
    mock_arxiv.status = SourceStatus.SUCCESS
    mock_arxiv.collect.return_value = [
        ArxivPaper(
            title="Transformer Scaling",
            summary="A study on scaling laws.",
            link="https://arxiv.org/abs/2611.1111",
            authors="Dr. AI",
            category="cs.LG",
            published_date="2026-11-13"
        )
    ]

    mock_ai = MagicMock()
    mock_ai.synthesize.return_value = ExecutiveBriefing(
        sector_events="Sector update",
        software_opensource="Software update",
        ai_research="AI update",
        generated_by_ai=True
    )

    mock_concept_engine = MagicMock()
    mock_concept_engine.run_learning_cycle.return_value = LearningBundle(status=SourceStatus.SKIPPED)
    mock_concept_gen = MagicMock()

    mock_report_gen = MagicMock()
    mock_report_gen.write_report.return_value = tmp_path / "2026-11-13.md"

    mock_readme_updater = MagicMock()
    mock_readme_updater.update.return_value = True
    mock_health = MagicMock()

    pipeline = RadarPipeline(
        hn_collector=mock_hn,
        github_collector=mock_github,
        hf_collector=mock_hf,
        arxiv_collector=mock_arxiv,
        ai_summarizer=mock_ai,
        concept_engine=mock_concept_engine,
        concept_generator=mock_concept_gen,
        report_generator=mock_report_gen,
        readme_updater=mock_readme_updater,
        health_tracker=mock_health
    )

    result = pipeline.run(date_str="2026-11-13")
    assert result.is_healthy
    assert len(result.hn_items) == 1
    assert len(result.github_items) == 1
    assert len(result.huggingface_items) == 1
    assert len(result.arxiv_items) == 1
    assert result.executive_briefing is not None
    assert result.report_file is not None
    mock_concept_gen.sync_latest_radar_data.assert_called_once()
    mock_health.record_run.assert_called_once()


def test_pipeline_survives_concept_engine_failure(tmp_path):
    """Ensures a ConceptEngine outage never breaks the daily 25-trend radar streak."""
    mock_hn = MagicMock()
    mock_hn.status = SourceStatus.SUCCESS
    mock_hn.collect.return_value = [
        TrendItem(
            title="Rust AI",
            url="https://github.com/rust-ai",
            hn_url="https://news.ycombinator.com/item?id=1",
            points=200,
            comments=50
        )
    ]
    mock_empty = MagicMock()
    mock_empty.status = SourceStatus.EMPTY
    mock_empty.collect.return_value = []

    mock_ai = MagicMock()
    mock_ai.synthesize.return_value = ExecutiveBriefing("S", "Y", "A", generated_by_ai=True)

    failing_engine = MagicMock()
    failing_engine.run_learning_cycle.side_effect = RuntimeError("Gemini quota hit")

    mock_report_gen = MagicMock()
    mock_report_gen.write_report.return_value = tmp_path / "2026-12-06.md"
    mock_readme_updater = MagicMock()
    mock_readme_updater.update.return_value = True
    mock_health = MagicMock()

    pipeline = RadarPipeline(
        hn_collector=mock_hn,
        github_collector=mock_empty,
        hf_collector=mock_empty,
        arxiv_collector=mock_empty,
        ai_summarizer=mock_ai,
        concept_engine=failing_engine,
        concept_generator=MagicMock(),
        report_generator=mock_report_gen,
        readme_updater=mock_readme_updater,
        health_tracker=mock_health
    )

    result = pipeline.run(date_str="2026-12-06")
    assert result.is_healthy
    assert result.learning_bundle is not None
    assert result.learning_bundle.status == SourceStatus.FAILED
    assert result.readme_updated is True
    mock_health.record_run.assert_called_once()


def test_pipeline_run_concept_only(tmp_path):
    """Verifies on-demand 'Bunu Öğret' mode publishes guide without calling news collectors."""
    mock_hn = MagicMock()
    guide = ConceptGuide(
        slug="energy-based-models",
        title="Energy-Based Models (EBM)",
        short_name="EBM",
        category="Model Mimarileri",
        difficulty="Orta",
        created_date="2026-12-06",
        source_type="custom",
        source_context="Test",
        one_liner="Enerji skoru tabanlı üretken model.",
        analogy="Analoji",
        technical_explanation="Açıklama",
        why_it_matters="Önemli"
    )
    mock_engine = MagicMock()
    mock_engine.run_learning_cycle.return_value = LearningBundle(concept=guide, status=SourceStatus.SUCCESS)
    mock_engine.load_index.return_value = {"concepts": [guide.to_dict()], "slug_map": {"ebm": guide.slug}}
    mock_engine.load_glossary.return_value = []
    mock_engine.load_queue.return_value = []

    mock_gen = MagicMock()
    mock_gen.publish_all.return_value = tmp_path / "energy-based-models.md"
    mock_health = MagicMock()

    pipeline = RadarPipeline(
        hn_collector=mock_hn,
        concept_engine=mock_engine,
        concept_generator=mock_gen,
        health_tracker=mock_health
    )
    bundle = pipeline.run_concept_only(custom_topic="Energy-Based Models", date_str="2026-12-06")

    assert bundle.concept is not None
    assert bundle.concept.slug == "energy-based-models"
    assert bundle.concept_file == tmp_path / "energy-based-models.md"
    mock_hn.collect.assert_not_called()
    mock_gen.publish_all.assert_called_once()
    mock_health.record_run.assert_called_once()


def test_pipeline_aborts_on_total_empty_data():
    """Validates that empty data triggers PipelineExecutionError and logs OUTAGE telemetry."""
    mock_hn = MagicMock()
    mock_hn.status = SourceStatus.EMPTY
    mock_hn.collect.return_value = []

    mock_github = MagicMock()
    mock_github.status = SourceStatus.EMPTY
    mock_github.collect.return_value = []

    mock_hf = MagicMock()
    mock_hf.status = SourceStatus.EMPTY
    mock_hf.collect.return_value = []

    mock_arxiv = MagicMock()
    mock_arxiv.status = SourceStatus.EMPTY
    mock_arxiv.collect.return_value = []

    mock_health = MagicMock()
    pipeline = RadarPipeline(
        hn_collector=mock_hn,
        github_collector=mock_github,
        hf_collector=mock_hf,
        arxiv_collector=mock_arxiv,
        health_tracker=mock_health
    )

    with pytest.raises(PipelineExecutionError, match="CRITICAL PIPELINE FAILURE"):
        pipeline.run(date_str="2026-11-13", exit_on_critical_failure=False)

    mock_health.record_run.assert_called_once()
    assert mock_health.record_run.call_args.kwargs["overall_status"] == "OUTAGE"


def test_learn_cli_clean_topic_title():
    from src.learn import clean_topic_title

    assert clean_topic_title("[Learn] Model Context Protocol (MCP)") == "Model Context Protocol (MCP)"
    assert clean_topic_title("Öğren: Energy-Based Models") == "Energy-Based Models"
    assert clean_topic_title("  KV-Cache  ") == "KV-Cache"
    assert clean_topic_title("   ") is None
