"""
Unit tests for ConceptGenerator (v5.0 Markdown encyclopedia & GitHub Pages JSON sync).
"""

import json
from src.generators.concept_generator import ConceptGenerator
from src.models import ComparisonRow, ConceptGuide, QuizQuestion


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
    assert glossary_json["total_terms"] == 1
