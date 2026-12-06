"""
Unit tests for ConceptGenerator (v5.0 Markdown encyclopedia & GitHub Pages JSON sync).
"""

import json
from src.generators.concept_generator import ConceptGenerator
from src.models import (
    ArxivPaper,
    ComparisonRow,
    ConceptGuide,
    CoreComponent,
    ExecutiveBriefing,
    GithubRepoItem,
    HuggingFacePaperItem,
    LearningBundle,
    PitfallItem,
    QuizQuestion,
    ReadingResource,
    SourceStatus,
    TrendItem
)


def _sample_guide() -> ConceptGuide:
    return ConceptGuide(
        slug="model-context-protocol",
        title="Model Context Protocol (MCP)",
        short_name="MCP",
        category="Protokoller & Araçlar",
        difficulty="Temel",
        created_date="2026-12-06",
        source_type="custom",
        source_context="Kullanıcı isteği",
        one_liner="LLM ajanlarının harici araçlara ve veri kaynaklarına bağlanması için açık standart USB-C protokolü.",
        analogy="Her cihaz için ayrı şarj kablosu taşımak yerine tek bir USB-C standardı kullanmak gibidir.",
        technical_explanation="MCP, istemci (host/LLM uygulaması) ile sunucu (araç/veri sağlayıcı) arasında JSON-RPC 2.0 üzerinden standart bir arayüz tanımlar.",
        why_it_matters="N adet model x M adet araç entegrasyon kaosunu N + M ölçeğine indirir.",
        comparisons=[
            ComparisonRow(
                alternative="Özel REST | Function Calling",
                difference="Her uygulama için sıfırdan yapıştırıcı kod gerektirir.",
                when_to_choose="Tek bir izole araç varsa basit function calling yeterlidir; çoklu araç ekosisteminde MCP seçilir."
            )
        ],
        mermaid_diagram='flowchart LR\n  Host["AI Host"] --> Client["MCP Client"] --> Server["MCP Server"]',
        how_to_code_lang="json",
        how_to_code='{"jsonrpc": "2.0", "method": "tools/list", "id": 1}',
        how_to_explanation="MCP istemcisinin sunucudan mevcut araç listesini isteme çağrısı.",
        real_world_uses=["IDE ajanlarına veritabanı/GitHub erişimi verme"],
        when_not_to_use=["Harici veri bağlantısı gerektirmeyen tek atışlık promptlar"],
        quiz=[
            QuizQuestion(
                question="MCP hangi mesajlaşma protokolü üzerinde çalışır?",
                answer="JSON-RPC 2.0 üzerinde çalışır."
            )
        ],
        related_concepts=["AI Agent Harness", "Energy-Based Models"],
        aliases=["MCP"]
    )


def test_concept_generator_writes_markdown_and_cross_links(tmp_path):
    concepts_dir = tmp_path / "concepts"
    docs_data_dir = tmp_path / "docs" / "data"
    gen = ConceptGenerator(concepts_dir=concepts_dir, docs_data_dir=docs_data_dir)

    guide = _sample_guide()
    slug_map = {
        "model-context-protocol": "model-context-protocol",
        "ai-agent-harness": "ai-agent-harness"
    }

    md_path = gen.write_concept_file(guide, slug_map=slug_map)
    assert md_path.exists()
    content = md_path.read_text(encoding="utf-8")

    assert "# Model Context Protocol (MCP)" in content
    assert "```mermaid" in content
    assert "Özel REST \\| Function Calling" in content
    assert "<details>" in content
    # Existing concept linked, queued concept marked as queued
    assert "[AI Agent Harness](ai-agent-harness.md)" in content
    assert "**Energy-Based Models** *(Öğrenme Kuyruğuna Eklendi)*" in content


def test_publish_all_rebuilds_encyclopedia_and_portal_json(tmp_path):
    concepts_dir = tmp_path / "concepts"
    docs_data_dir = tmp_path / "docs" / "data"
    gen = ConceptGenerator(concepts_dir=concepts_dir, docs_data_dir=docs_data_dir)

    guide = _sample_guide()
    index_data = {
        "concepts": [guide.to_dict()],
        "slug_map": {"mcp": guide.slug, guide.slug: guide.slug}
    }
    glossary = [
        {
            "term": "JSON-RPC",
            "slug": "json-rpc",
            "category": "Protokoller & Araçlar",
            "definition": "JSON formatında hafif uzaktan yordam çağrısı protokolü.",
            "example": "MCP sunucuları istemcilerle JSON-RPC konuşur.",
            "date_str": "2026-12-06"
        }
    ]
    queue = [
        {"topic": "Energy-Based Models (EBM)", "category": "Model Mimarileri", "priority": "high"}
    ]

    latest_path = gen.publish_all(
        index_data=index_data,
        glossary_terms=glossary,
        queue=queue,
        latest_guide=guide,
        date_str="2026-12-06"
    )

    assert latest_path == concepts_dir / "model-context-protocol.md"
    assert (concepts_dir / "README.md").exists()
    readme_text = (concepts_dir / "README.md").read_text(encoding="utf-8")
    assert "Model Context Protocol (MCP)" in readme_text
    assert "JSON-RPC" in readme_text
    assert "Energy-Based Models (EBM)" in readme_text

    concepts_json = json.loads((docs_data_dir / "concepts.json").read_text(encoding="utf-8"))
    glossary_json = json.loads((docs_data_dir / "glossary.json").read_text(encoding="utf-8"))
    assert concepts_json["total_concepts"] == 1
    assert concepts_json["concepts"][0]["slug"] == "model-context-protocol"
    assert concepts_json["concepts"][0]["detail_url"] == "data/concepts/model-context-protocol.json"
    # Verify lazy-loaded full detail JSON exists
    detail_file = docs_data_dir / "concepts" / "model-context-protocol.json"
    assert detail_file.exists()
    detail_data = json.loads(detail_file.read_text(encoding="utf-8"))
    assert "JSON-RPC 2.0" in detail_data["technical_explanation"]
    assert glossary_json["total_terms"] == 1


def test_concept_generator_renders_masterclass_sections_and_latest_radar(tmp_path):
    concepts_dir = tmp_path / "concepts"
    docs_data_dir = tmp_path / "docs" / "data"
    gen = ConceptGenerator(concepts_dir=concepts_dir, docs_data_dir=docs_data_dir)

    master_guide = ConceptGuide(
        slug="energy-based-models",
        title="Energy-Based Models (EBM)",
        short_name="EBM",
        category="Model Mimarileri",
        difficulty="İleri",
        created_date="2026-12-06",
        source_type="custom",
        source_context="Masterclass Test",
        one_liner="Enerji skoru tabanlı üretken model.",
        analogy="Vadi ve top analojisi.",
        technical_explanation="Paragraf 1.\n\nParagraf 2.",
        why_it_matters="Normalizasyon kısıtını kaldırır.",
        core_components=[
            CoreComponent(name="Energy Function E(x)", role="Skorlayıcı", detail="Uyumlu girdilere düşük enerji verir.")
        ],
        step_by_step_flow=["Adım 1: Aday girdi üret", "Adım 2: Enerji gradyanını indir"],
        math_or_mechanics_intuition="Partition Function Z yerine göreli enerji farkı optimize edilir.",
        production_pitfalls=[
            PitfallItem(pitfall="Inference yavaşlığı", solution="Replay buffer ve kısa Langevin zincirleri kullan.")
        ],
        further_reading=[
            ReadingResource(title="A Tutorial on Energy-Based Learning (LeCun)", resource_type="Makale", why_read="Temel teori.")
        ]
    )

    md = gen.render_concept_markdown(master_guide)
    assert "## 🧩 Temel Yapı Taşları (Core Components)" in md
    assert "### 🔹 Energy Function E(x)" in md
    assert "## 🔄 Adım Adım Çalışma Akışı" in md
    assert "1. Aday girdi üret" in md
    assert "1. Adım 1:" not in md
    assert "## 📐 Mekanik & Matematiksel Sezgi" in md
    assert "## 🚨 Üretim Ortamı Tuzakları & Çözümleri" in md
    assert "## 📚 Derinleşmek İçin Temel Kaynaklar" in md

    radar_path = gen.sync_latest_radar_data(
        date_str="2026-12-06",
        hn_items=[TrendItem(title="HN Story", url="https://hn.com", hn_url="https://hn.com", points=100, comments=10)],
        github_items=[GithubRepoItem(name="org/repo", url="https://github.com/org/repo", description="desc", language="Rust", stars=50, forks=5)],
        hf_items=[HuggingFacePaperItem(title="HF Paper", url="https://hf.co/1", authors="A", upvotes=10, num_comments=2, summary="sum")],
        arxiv_items=[ArxivPaper(title="AX Paper", summary="sum", link="https://arxiv.org/abs/1", authors="B")],
        briefing=ExecutiveBriefing("S", "Y", "A", generated_by_ai=True),
        learning_bundle=LearningBundle(concept=master_guide, status=SourceStatus.SUCCESS)
    )
    radar_json = json.loads(radar_path.read_text(encoding="utf-8"))
    assert radar_json["total_trends"] == 4
    assert radar_json["spotlight_concept"]["slug"] == "energy-based-models"
    assert radar_json["briefing"]["sector_events"] == "S"
