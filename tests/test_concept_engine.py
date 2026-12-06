"""
Unit tests for GeminiClient JSON parsing and ConceptEngine (v5.0).
Covers slug normalization, alias deduplication, hybrid priority selection,
self-expanding topic queue, and daily Mini Sözlük extraction.
"""

import json
from unittest.mock import MagicMock

from src.models import (
    ArxivPaper,
    ConceptGuide,
    GithubRepoItem,
    HuggingFacePaperItem,
    SourceStatus,
    TrendItem
)
from src.processors.concept_engine import (
    ConceptEngine,
    extract_aliases,
    normalize_slug,
    sanitize_mermaid
)
from src.processors.gemini_client import GeminiClient


def _make_sample_gemini_concept_json() -> dict:
    return {
        "title": "Energy-Based Models (EBM)",
        "short_name": "EBM",
        "category": "Model Mimarileri",
        "difficulty": "Orta",
        "one_liner": "Veri noktalarına olasılık yerine düşük/yüksek enerji skoru atayan esnek üretken model ailesi.",
        "analogy": "Bir topun vadide en alçak noktaya yuvarlanması gibi, EBM de tutarlı verileri düşük enerji çukurlarına yerleştirir.",
        "technical_explanation": "EBM'ler doğrudan normalize olasılık yoğunluğu hesaplamak yerine skaler bir enerji fonksiyonu E(x) öğrenir.\n\nÇıkarım sırasında gradyan tabanlı optimizasyon (ör. Langevin Dynamics) ile düşük enerjili çıktılar bulunur.",
        "why_it_matters": "Normalizasyon sabiti kısıtını ortadan kaldırarak çok daha esnek mimariler kurulmasına izin verir.",
        "comparisons": [
            {
                "alternative": "Autoregressive LLM",
                "difference": "Token token sırayla üretmek yerine bütün çıktıyı enerji skoruyla global değerlendirir.",
                "when_to_choose": "Planlama ve global tutarlılık kritik olduğunda EBM yaklaşımı öne çıkar."
            }
        ],
        "mermaid_diagram": "```mermaid\nflowchart LR\n  A[\"Girdi (x)\"] --> B[\"Enerji Fonksiyonu E(x)\"]\n```",
        "how_to_code_lang": "python",
        "how_to_code": "def energy(x):\n    return (x ** 2).sum()",
        "how_to_explanation": "Basit bir kuadratik enerji fonksiyonu örneği.",
        "real_world_uses": ["Robotik yörünge planlama", "Anomali tespiti"],
        "when_not_to_use": ["Düşük gecikmeli basit sınıflandırma görevleri"],
        "quiz": [
            {
                "question": "EBM'lerde geçerli bir veri noktası yüksek mi yoksa düşük mü enerjiye sahiptir?",
                "answer": "Düşük enerjiye sahiptir; model uyumlu verilere düşük enerji skoru atar."
            },
            {
                "question": "EBM'lerin eğitimini zorlaştıran temel faktör nedir?",
                "answer": "Negatif örneklerin (yüksek enerji verilerinin) verimli örneklenmesi gerekir."
            }
        ],
        "related_concepts": ["Contrastive Divergence", "Langevin Dynamics", "Flow Matching"],
        "aliases": ["EBM", "Energy Based Model"]
    }


def test_normalize_slug_and_aliases():
    assert normalize_slug("Energy-Based Models (EBM)") == "energy-based-models"
    assert normalize_slug("Yapay Zeka Ölçekleme") == "yapay-zeka-olcekleme"
    aliases = extract_aliases("State Space Models (SSM / Mamba)")
    assert "state-space-models" in aliases
    assert "ssm" in aliases
    assert "mamba" in aliases


def test_sanitize_mermaid_strips_fences_and_ensures_header():
    raw = "```mermaid\nflowchart LR\n  A --> B\n```"
    assert sanitize_mermaid(raw) == "flowchart LR\n  A --> B"
    assert sanitize_mermaid("A --> B").startswith("flowchart TD\n")


def test_gemini_client_parse_json_fenced_and_raw():
    assert GeminiClient.parse_json_response('{"ok": true}') == {"ok": True}
    assert GeminiClient.parse_json_response('```json\n{"a": 1}\n```') == {"a": 1}
    assert GeminiClient.parse_json_response('Here is JSON:\n{"x": "y"}\nThanks!') == {"x": "y"}
    assert GeminiClient.parse_json_response("not valid json") is None


def test_select_next_topic_priority_order(tmp_path):
    index_path = tmp_path / "concepts_index.json"
    queue_path = tmp_path / "topic_queue.json"
    glossary_path = tmp_path / "glossary.json"

    queue_path.write_text(json.dumps({
        "queue": [
            {"topic": "Normal Topic", "category": "Model Mimarileri", "priority": "normal"},
            {"topic": "Model Context Protocol (MCP)", "category": "Protokoller & Araçlar", "priority": "high"}
        ]
    }), encoding="utf-8")

    mock_client = MagicMock(spec=GeminiClient)
    mock_client.is_configured = True
    engine = ConceptEngine(mock_client, index_path, queue_path, glossary_path)

    # 1. Explicit custom_topic wins over everything
    pick_custom = engine.select_next_topic(custom_topic="AI Agent Harness")
    assert pick_custom[0] == "AI Agent Harness"
    assert pick_custom[2] == "custom"

    # 2. High priority queue wins over trends & normal queue
    pick_high = engine.select_next_topic()
    assert pick_high[0] == "Model Context Protocol (MCP)"
    assert pick_high[2] == "curriculum"

    # 3. After high priority is covered, trend discovery runs before normal queue
    index_path.write_text(json.dumps({
        "concepts": [{"slug": "model-context-protocol", "title": "Model Context Protocol (MCP)"}],
        "slug_map": {"mcp": "model-context-protocol", "model-context-protocol": "model-context-protocol"}
    }), encoding="utf-8")

    mock_client.generate_json.return_value = {
        "found": True,
        "topic": "Speculative Decoding",
        "category": "Inference & Sistem",
        "source_context": "Bugünün ArXiv makalesinden."
    }
    sample_hn = [TrendItem(title="Fast LLM Decoding", url="https://hn.com", hn_url="https://hn.com", points=100, comments=10)]
    pick_trend = engine.select_next_topic(hn_items=sample_hn)
    assert pick_trend[0] == "Speculative Decoding"
    assert pick_trend[2] == "trend"

    # 4. If trend discovery returns found=False, fallback to normal queue
    mock_client.generate_json.return_value = {"found": False}
    pick_normal = engine.select_next_topic(hn_items=sample_hn)
    assert pick_normal[0] == "Normal Topic"
    assert pick_normal[2] == "curriculum"


def test_generate_concept_guide_registers_aliases_and_expands_queue(tmp_path):
    index_path = tmp_path / "concepts_index.json"
    queue_path = tmp_path / "topic_queue.json"
    glossary_path = tmp_path / "glossary.json"

    queue_path.write_text(json.dumps({
        "queue": [
            {"topic": "Energy-Based Models (EBM)", "category": "Model Mimarileri", "priority": "high"},
            {"topic": "Flow Matching", "category": "Model Mimarileri", "priority": "normal"}
        ]
    }), encoding="utf-8")

    mock_client = MagicMock(spec=GeminiClient)
    mock_client.is_configured = True
    mock_client.generate_json.return_value = _make_sample_gemini_concept_json()

    engine = ConceptEngine(mock_client, index_path, queue_path, glossary_path)
    bundle = engine.run_learning_cycle(date_str="2026-12-06", include_glossary=False)

    assert bundle.status == SourceStatus.SUCCESS
    assert bundle.concept is not None
    assert bundle.concept.slug == "energy-based-models"
    assert bundle.concept.mermaid_diagram.startswith("flowchart LR")

    # Alias deduplication must catch EBM, Energy-Based Model, etc.
    assert engine.is_already_covered("EBM") is True
    assert engine.is_already_covered("Energy Based Model") is True
    assert engine.is_already_covered("Unseen Concept") is False

    # Queue must drop processed EBM, avoid duplicating Flow Matching, and add new related concepts
    updated_queue = [q["topic"] for q in engine.load_queue()]
    assert "Energy-Based Models (EBM)" not in updated_queue
    assert updated_queue.count("Flow Matching") == 1
    assert "Contrastive Divergence" in updated_queue
    assert "Langevin Dynamics" in updated_queue


def test_generate_daily_glossary_and_deduplication(tmp_path):
    index_path = tmp_path / "concepts_index.json"
    queue_path = tmp_path / "topic_queue.json"
    glossary_path = tmp_path / "glossary.json"

    mock_client = MagicMock(spec=GeminiClient)
    mock_client.is_configured = True
    mock_client.generate_json.return_value = {
        "terms": [
            {
                "term": "KV-Cache",
                "category": "Inference & Sistem",
                "definition": "Attention katmanındaki anahtar ve değer tensörlerini önbellekte tutarak üretimi hızlandırır.",
                "example": "Uzun sohbetlerde ilk tokenların yeniden hesaplanmasını önler."
            },
            {
                "term": "RLVR",
                "category": "Eğitim & Hizalama",
                "definition": "Doğrulanabilir ödül fonksiyonlarıyla (kod testi, matematik sonucu) pekiştirmeli öğrenme yöntemidir.",
                "example": "DeepSeek-R1 benzeri akıl yürütme modellerinin eğitiminde kullanılır."
            }
        ]
    }

    engine = ConceptEngine(mock_client, index_path, queue_path, glossary_path)
    hn = [TrendItem(title="KV-Cache Optimization", url="https://hn.com", hn_url="https://hn.com", points=50, comments=5)]
    terms = engine.generate_daily_glossary(hn, [], [], [], date_str="2026-12-06")

    assert len(terms) == 2
    assert terms[0].slug == "kv-cache"
    assert len(engine.load_glossary()) == 2

    # Second call with same payload should not duplicate existing terms
    dup_terms = engine.generate_daily_glossary(hn, [], [], [], date_str="2026-12-06")
    assert dup_terms == []
    assert len(engine.load_glossary()) == 2


def test_learning_cycle_skips_gracefully_without_api_key(tmp_path):
    mock_client = GeminiClient(api_key="")
    engine = ConceptEngine(
        mock_client,
        tmp_path / "index.json",
        tmp_path / "queue.json",
        tmp_path / "glossary.json"
    )
    bundle = engine.run_learning_cycle(date_str="2026-12-06")
    assert bundle.status == SourceStatus.SKIPPED
    assert bundle.concept is None
    assert bundle.glossary_terms == []
