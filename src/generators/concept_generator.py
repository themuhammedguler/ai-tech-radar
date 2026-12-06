"""
Concept Knowledge Base & Web Portal Data Generator (v6.0 Masterclass + Radar Export).
Produces atomically:
1. Masterclass Markdown guides in `concepts/<slug>.md`
2. Categorized encyclopedia index in `concepts/README.md`
3. Synced JSON bundles in `docs/data/concepts.json`, `docs/data/glossary.json`,
   and `docs/data/latest_radar.json` for the interactive GitHub Pages portal.
"""

from datetime import datetime
from pathlib import Path
import re
from typing import Any, Optional

from src.config import (
    CONCEPT_CATEGORIES,
    CONCEPTS_DIR,
    DOCS_DATA_DIR,
    GITHUB_PAGES_URL
)
from src.logging_config import logger
from src.models import (
    ArxivPaper,
    ConceptGuide,
    ExecutiveBriefing,
    GithubRepoItem,
    HuggingFacePaperItem,
    LearningBundle,
    TrendItem
)
from src.processors.concept_engine import extract_aliases
from src.utils.file_io import write_json_atomic, write_text_atomic


def _escape_table_cell(text: str) -> str:
    """Safely escapes Markdown table delimiters and newlines inside cells."""
    return " ".join(str(text or "").split()).replace("|", "\\|")


class ConceptGenerator:
    """Generates Masterclass Markdown concept guides, encyclopedia index, and portal JSON data."""

    def __init__(
        self,
        concepts_dir: Path = CONCEPTS_DIR,
        docs_data_dir: Path = DOCS_DATA_DIR
    ):
        self.concepts_dir = concepts_dir
        self.docs_data_dir = docs_data_dir
        self.concepts_dir.mkdir(parents=True, exist_ok=True)
        self.docs_data_dir.mkdir(parents=True, exist_ok=True)

    def render_concept_markdown(
        self,
        guide: ConceptGuide,
        slug_map: Optional[dict[str, str]] = None
    ) -> str:
        """Renders a ConceptGuide into a rich, structured Masterclass engineering Markdown page."""
        slug_lookup = slug_map or {}
        source_labels = {
            "custom": "🎯 Özel İstek ('Bunu Öğret')",
            "trend": "🔥 Günün Trendlerinden Keşfedildi",
            "curriculum": "🧭 AI Mühendislik Müfredatı"
        }
        source_label = source_labels.get(guide.source_type, guide.source_type)

        lines = [
            f"[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı]({GITHUB_PAGES_URL}#concept={guide.slug})",
            "",
            f"# {guide.title}",
            "",
            f"> **Kategori:** `{guide.category}` | **Seviye:** `{guide.difficulty}` | **Tarih:** `{guide.created_date}` | **Kaynak:** {source_label}",
            "",
            f"> 💡 **Tek Cümlede:** {guide.one_liner}",
            ""
        ]

        if guide.source_context:
            lines.extend([f"*Bağlam: {guide.source_context}*", ""])

        lines.extend([
            "---",
            "",
            "## 🎯 Sezgisel Analoji (Hiç Bilmeyene)",
            "",
            guide.analogy or "Bu kavramın temel mantığı aşağıda detaylandırılmıştır.",
            "",
            "---",
            "",
            "## ⚙️ Derinlemesine Mühendislik Özeti",
            "",
            guide.technical_explanation or guide.one_liner,
            "",
            "---",
            "",
            "## 🚀 Neden Önemli? Hangi Problemi Çözer?",
            "",
            guide.why_it_matters or "Modern AI sistemlerinde verimlilik ve yetenek artışı sağlar.",
            ""
        ])

        if guide.core_components:
            lines.extend(["---", "", "## 🧩 Temel Yapı Taşları (Core Components)", ""])
            for comp in guide.core_components:
                lines.extend([
                    f"### 🔹 {comp.name}",
                    f"- **Rolü:** {comp.role}",
                    f"- **Detay:** {comp.detail}",
                    ""
                ])

        if guide.step_by_step_flow:
            lines.extend(["---", "", "## 🔄 Adım Adım Çalışma Akışı", ""])
            for idx, step in enumerate(guide.step_by_step_flow, 1):
                clean_step = re.sub(
                    r"^\s*(?:Adım\s*\d+\s*[:.)-]?\s*|Step\s*\d+\s*[:.)-]?\s*|\d+[.)]\s*)",
                    "",
                    step,
                    flags=re.IGNORECASE
                ).strip()
                lines.append(f"{idx}. {clean_step or step}")
            lines.append("")

        if guide.math_or_mechanics_intuition:
            lines.extend([
                "---",
                "",
                "## 📐 Mekanik & Matematiksel Sezgi",
                "",
                guide.math_or_mechanics_intuition,
                ""
            ])

        if guide.mermaid_diagram:
            lines.extend([
                "---",
                "",
                "## 🗺️ Mimari & Akış Diyagramı",
                "",
                "```mermaid",
                guide.mermaid_diagram,
                "```",
                ""
            ])

        if guide.comparisons:
            lines.extend([
                "---",
                "",
                "## ⚖️ Alternatiflerle Karşılaştırma",
                "",
                "| Alternatif | Temel Fark | Ne Zaman Hangisi Seçilmeli? |",
                "|------------|------------|-----------------------------|"
            ])
            for row in guide.comparisons:
                lines.append(
                    f"| **{_escape_table_cell(row.alternative)}** | {_escape_table_cell(row.difference)} | {_escape_table_cell(row.when_to_choose)} |"
                )
            lines.append("")

        if guide.how_to_code:
            lines.extend([
                "---",
                "",
                "## 💻 Nasıl Yapılır? (Uygulamalı Kod Örneği)",
                "",
                f"```{guide.how_to_code_lang}",
                guide.how_to_code,
                "```",
                ""
            ])
            if guide.how_to_explanation:
                lines.extend([guide.how_to_explanation, ""])

        if guide.real_world_uses or guide.when_not_to_use:
            lines.extend(["---", "", "## 🌍 Gerçek Dünya Kullanımı & Trade-off'lar", ""])
            if guide.real_world_uses:
                lines.append("### ✅ Nerede Kullanılır?")
                for use in guide.real_world_uses:
                    lines.append(f"- {use}")
                lines.append("")
            if guide.when_not_to_use:
                lines.append("### ⚠️ Ne Zaman Seçilmemeli?")
                for caveat in guide.when_not_to_use:
                    lines.append(f"- {caveat}")
                lines.append("")

        if guide.production_pitfalls:
            lines.extend(["---", "", "## 🚨 Üretim Ortamı Tuzakları & Çözümleri", ""])
            for item in guide.production_pitfalls:
                lines.extend([
                    f"- **Tuzak:** {item.pitfall}  ",
                    f"  **Çözüm:** {item.solution}",
                    ""
                ])

        if guide.quiz:
            lines.extend([
                "---",
                "",
                "## 🧪 Kendini Test Et (Senaryo Soruları)",
                ""
            ])
            for idx, q in enumerate(guide.quiz, 1):
                lines.extend([
                    f"**Soru {idx}:** {q.question}",
                    "",
                    "<details>",
                    "<summary>💡 Cevabı Gör</summary>",
                    "",
                    q.answer,
                    "",
                    "</details>",
                    ""
                ])

        if guide.further_reading:
            lines.extend(["---", "", "## 📚 Derinleşmek İçin Temel Kaynaklar", ""])
            for res in guide.further_reading:
                lines.append(f"- **{res.title}** `{res.resource_type}` — {res.why_read}")
            lines.append("")

        if guide.related_concepts:
            lines.extend([
                "---",
                "",
                "## 🔗 Sırada Ne Var? (Bağlantılı Kavramlar)",
                ""
            ])
            for rel in guide.related_concepts:
                matched_slug = None
                for alias in extract_aliases(rel):
                    if alias in slug_lookup:
                        matched_slug = slug_lookup[alias]
                        break
                if matched_slug and matched_slug != guide.slug:
                    lines.append(f"- **[{rel}]({matched_slug}.md)** *(Bilgi Bankasında Mevcut)*")
                else:
                    lines.append(f"- **{rel}** *(Öğrenme Kuyruğuna Eklendi)*")
            lines.append("")

        lines.extend([
            "---",
            "*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Masterclass AI Mühendisi seviyesinde üretilmiştir.*",
            ""
        ])
        return "\n".join(lines)

    def write_concept_file(
        self,
        guide: ConceptGuide,
        slug_map: Optional[dict[str, str]] = None
    ) -> Path:
        """Atomically writes an individual concept Markdown file into concepts/<slug>.md."""
        content = self.render_concept_markdown(guide, slug_map=slug_map)
        out_path = self.concepts_dir / f"{guide.slug}.md"
        write_text_atomic(out_path, content)
        logger.info(f"Concept guide written to {out_path}")
        return out_path

    def rebuild_encyclopedia_readme(
        self,
        concepts: list[dict[str, Any]],
        glossary_terms: list[dict[str, Any]],
        queue: list[dict[str, Any]]
    ) -> Path:
        """Atomically generates concepts/README.md with categorized encyclopedia index and Mini Sözlük."""
        lines = [
            "# 🧠 AI Kavramlar Bilgi Bankası (Ansiklopedi)",
            "",
            f"> **Toplam Derin Rehber:** `{len(concepts)}` | **Mini Sözlük Terimi:** `{len(glossary_terms)}` | **Sıradaki Kuyruk:** `{len(queue)}` kavram  ",
            f"> 🌐 **İnteraktif Web Portalı (Arama, Quiz, Kavram Haritası & İlerleme):** [{GITHUB_PAGES_URL}]({GITHUB_PAGES_URL})",
            "",
            "Bu bilgi bankası, her gün **AI & Tech Daily Radar** hibrit öğrenme motoru tarafından tekrar etmeden otomatik olarak büyütülür. İstediğin bir kavramı hemen eklemek için GitHub Actions üzerinden **`Run workflow → mode: concept_only`** seçeneğini kullanabilir veya repoda **`learn`** etiketli bir Issue açabilirsin.",
            "",
            "---",
            ""
        ]

        if not concepts:
            lines.extend([
                "*Henüz derin rehber üretilmedi. İlk koşuda otomatik olarak eklenecektir.*",
                ""
            ])
        else:
            grouped: dict[str, list[dict[str, Any]]] = {cat: [] for cat in CONCEPT_CATEGORIES}
            for c in concepts:
                cat = c.get("category", "Model Mimarileri")
                grouped.setdefault(cat, []).append(c)

            for cat_name, items in grouped.items():
                if not items:
                    continue
                lines.extend([
                    f"## 📂 {cat_name} ({len(items)})",
                    "",
                    "| Kavram | Seviye | Tarih | Tek Cümlelik Özet |",
                    "|--------|:------:|:-----:|-------------------|"
                ])
                for item in items:
                    slug = item.get("slug", "")
                    title = _escape_table_cell(item.get("title", slug))
                    diff = _escape_table_cell(item.get("difficulty", "Orta"))
                    cdate = _escape_table_cell(item.get("created_date", ""))
                    one_liner = _escape_table_cell(item.get("one_liner", ""))
                    lines.append(f"| [**{title}**]({slug}.md) | `{diff}` | `{cdate}` | {one_liner} |")
                lines.append("")

        if glossary_terms:
            lines.extend([
                "---",
                "",
                "## 📖 Mini Sözlük (Hızlı Terimler)",
                "",
                "| Terim | Kategori | Kısa Tanım | Tarih |",
                "|-------|:--------:|------------|:-----:|"
            ])
            for t in glossary_terms[:60]:
                term = _escape_table_cell(t.get("term", ""))
                cat = _escape_table_cell(t.get("category", ""))
                defn = _escape_table_cell(t.get("definition", ""))
                tdate = _escape_table_cell(t.get("date_str", ""))
                lines.append(f"| **{term}** | `{cat}` | {defn} | `{tdate}` |")
            lines.append("")

        if queue:
            lines.extend([
                "---",
                "",
                "## 🧭 Sıradaki Öğrenme Kuyruğu (İlk 10)",
                ""
            ])
            for entry in queue[:10]:
                prio = "🔥 Öncelikli" if entry.get("priority") == "high" else "⏳ Kuyrukta"
                lines.append(f"- **{entry.get('topic', '')}** (`{entry.get('category', 'Genel')}`) — *{prio}*")
            lines.append("")

        readme_path = self.concepts_dir / "README.md"
        write_text_atomic(readme_path, "\n".join(lines))
        logger.info(f"Encyclopedia index updated at {readme_path}")
        return readme_path

    def sync_web_portal_data(
        self,
        concepts: list[dict[str, Any]],
        glossary_terms: list[dict[str, Any]],
        queue: list[dict[str, Any]],
        date_str: Optional[str] = None
    ) -> tuple[Path, Path]:
        """
        Atomically writes:
        - Lightweight index `docs/data/concepts.json` (fast initial load at 500+ guides)
        - Full per-concept detail payloads `docs/data/concepts/<slug>.json` (lazy-loaded on click)
        - `docs/data/glossary.json`
        """
        updated_at = date_str or datetime.now().strftime("%Y-%m-%d")
        detail_dir = self.docs_data_dir / "concepts"
        detail_dir.mkdir(parents=True, exist_ok=True)

        lightweight_concepts: list[dict[str, Any]] = []
        for c in concepts:
            if not isinstance(c, dict) or not c.get("slug"):
                continue
            slug = str(c["slug"]).strip()
            # Write full detail JSON for lazy-loading in portal modal
            write_json_atomic(detail_dir / f"{slug}.json", c)

            lightweight_concepts.append({
                "slug": slug,
                "title": c.get("title", slug),
                "short_name": c.get("short_name", c.get("title", slug)),
                "category": c.get("category", "Model Mimarileri"),
                "difficulty": c.get("difficulty", "Orta"),
                "created_date": c.get("created_date", ""),
                "source_type": c.get("source_type", "curriculum"),
                "one_liner": c.get("one_liner", ""),
                "is_masterclass": len(c.get("core_components") or []) > 0,
                "related_concepts": c.get("related_concepts") or [],
                "aliases": c.get("aliases") or [],
                "quiz": c.get("quiz") or [],
                "detail_url": f"data/concepts/{slug}.json"
            })

        concepts_payload = {
            "updated_at": updated_at,
            "total_concepts": len(lightweight_concepts),
            "categories": list(CONCEPT_CATEGORIES),
            "concepts": lightweight_concepts,
            "queue_preview": [
                {
                    "topic": q.get("topic", ""),
                    "category": q.get("category", "Model Mimarileri"),
                    "priority": q.get("priority", "normal")
                }
                for q in queue[:25]
            ]
        }

        glossary_payload = {
            "updated_at": updated_at,
            "total_terms": len(glossary_terms),
            "terms": glossary_terms
        }

        concepts_json = write_json_atomic(self.docs_data_dir / "concepts.json", concepts_payload)
        glossary_json = write_json_atomic(self.docs_data_dir / "glossary.json", glossary_payload)
        logger.info(
            f"Synced GitHub Pages portal data ({len(lightweight_concepts)} lightweight + lazy detail files, "
            f"{len(glossary_terms)} terms)."
        )
        return concepts_json, glossary_json

    def sync_latest_radar_data(
        self,
        date_str: str,
        hn_items: list[TrendItem],
        github_items: list[GithubRepoItem],
        hf_items: list[HuggingFacePaperItem],
        arxiv_items: list[ArxivPaper],
        briefing: Optional[ExecutiveBriefing] = None,
        learning_bundle: Optional[LearningBundle] = None
    ) -> Path:
        """Atomically writes docs/data/latest_radar.json for the web portal's 'Günün Radarı' tab."""
        payload: dict[str, Any] = {
            "date": date_str,
            "total_trends": len(hn_items) + len(github_items) + len(hf_items) + len(arxiv_items),
            "briefing": (
                {
                    "sector_events": briefing.sector_events,
                    "software_opensource": briefing.software_opensource,
                    "ai_research": briefing.ai_research,
                    "generated_by_ai": briefing.generated_by_ai,
                    "disclaimer": briefing.disclaimer
                }
                if briefing else None
            ),
            "spotlight_concept": (
                {
                    "slug": learning_bundle.concept.slug,
                    "title": learning_bundle.concept.title,
                    "category": learning_bundle.concept.category,
                    "difficulty": learning_bundle.concept.difficulty,
                    "one_liner": learning_bundle.concept.one_liner
                }
                if learning_bundle and learning_bundle.concept else None
            ),
            "daily_glossary": [
                t.to_dict() for t in (learning_bundle.glossary_terms if learning_bundle else [])
            ],
            "hackernews": [
                {
                    "title": it.title,
                    "url": it.url,
                    "hn_url": it.hn_url,
                    "points": it.points,
                    "comments": it.comments,
                    "category": it.category
                }
                for it in hn_items
            ],
            "github": [
                {
                    "name": r.name,
                    "url": r.url,
                    "description": r.description,
                    "language": r.language,
                    "stars": r.stars,
                    "forks": r.forks
                }
                for r in github_items
            ],
            "huggingface": [
                {
                    "title": p.title,
                    "url": p.url,
                    "authors": p.authors,
                    "upvotes": p.upvotes,
                    "num_comments": p.num_comments,
                    "summary": p.summary
                }
                for p in hf_items
            ],
            "arxiv": [
                {
                    "title": p.title,
                    "link": p.link,
                    "authors": p.authors,
                    "category": p.category,
                    "published_date": p.published_date,
                    "summary": p.summary,
                    "is_archived_fallback": p.is_archived_fallback
                }
                for p in arxiv_items
            ]
        }

        out_path = write_json_atomic(self.docs_data_dir / "latest_radar.json", payload)
        logger.info(f"Synced daily radar snapshot to {out_path} ({payload['total_trends']} trends).")
        return out_path

    def publish_all(
        self,
        index_data: dict[str, Any],
        glossary_terms: list[dict[str, Any]],
        queue: list[dict[str, Any]],
        latest_guide: Optional[ConceptGuide] = None,
        date_str: Optional[str] = None
    ) -> Optional[Path]:
        """
        Atomically writes/refreshes concept Markdown files, rebuilds concepts/README.md,
        and syncs JSON datasets for the GitHub Pages portal.
        """
        concepts = index_data.get("concepts", [])
        slug_map = index_data.get("slug_map", {})

        latest_path: Optional[Path] = None
        if latest_guide:
            latest_path = self.write_concept_file(latest_guide, slug_map=slug_map)

        for c_dict in concepts:
            if not isinstance(c_dict, dict) or not c_dict.get("slug"):
                continue
            if latest_guide and c_dict.get("slug") == latest_guide.slug:
                continue
            try:
                guide_obj = ConceptGuide.from_dict(c_dict)
                self.write_concept_file(guide_obj, slug_map=slug_map)
            except ValueError as e:
                logger.warning(f"Skipping invalid indexed concept '{c_dict.get('slug')}': {e}")

        self.rebuild_encyclopedia_readme(concepts=concepts, glossary_terms=glossary_terms, queue=queue)
        self.sync_web_portal_data(
            concepts=concepts,
            glossary_terms=glossary_terms,
            queue=queue,
            date_str=date_str
        )
        return latest_path
