"""
Concept Knowledge Base & Web Portal Data Generator (v5.0).
Produces:
1. Individual deep-dive Markdown guides in `concepts/<slug>.md`
2. Categorized encyclopedia index in `concepts/README.md`
3. Synced JSON data bundles in `docs/data/concepts.json` and `docs/data/glossary.json`
   for the interactive GitHub Pages learning portal.
"""

from datetime import datetime
import json
from pathlib import Path
from typing import Any, Optional

from src.config import (
    CONCEPT_CATEGORIES,
    CONCEPTS_DIR,
    DOCS_DATA_DIR,
    GITHUB_PAGES_URL
)
from src.logging_config import logger
from src.models import ConceptGuide
from src.processors.concept_engine import extract_aliases


def _escape_table_cell(text: str) -> str:
    """Safely escapes Markdown table delimiters and newlines inside cells."""
    return " ".join(str(text or "").split()).replace("|", "\\|")


class ConceptGenerator:
    """Generates Markdown concept guides, encyclopedia index, and GitHub Pages JSON data."""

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
        """Renders a ConceptGuide into a rich, structured practical engineering Markdown page."""
        slug_lookup = slug_map or {}
        source_labels = {
            "custom": "🎯 Özel İstek ('Bunu Öğret')",
            "trend": "🔥 Günün Trendlerinden Keşfedildi",
            "curriculum": "🧭 AI Mühendislik Müfredatı"
        }
        source_label = source_labels.get(guide.source_type, guide.source_type)

        lines = [
            f"[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı]({GITHUB_PAGES_URL})",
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
            "## ⚙️ Nasıl Çalışır? (Mühendislik Özeti)",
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
                "## 💻 Nasıl Yapılır? (Pratik Örnek)",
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

        if guide.quiz:
            lines.extend([
                "---",
                "",
                "## 🧪 Kendini Test Et (Aktif Hatırlama)",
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
            "*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Pratik AI Mühendisi seviyesinde üretilmiştir.*",
            ""
        ])
        return "\n".join(lines)

    def write_concept_file(
        self,
        guide: ConceptGuide,
        slug_map: Optional[dict[str, str]] = None
    ) -> Path:
        """Writes an individual concept Markdown file into concepts/<slug>.md."""
        self.concepts_dir.mkdir(parents=True, exist_ok=True)
        content = self.render_concept_markdown(guide, slug_map=slug_map)
        out_path = self.concepts_dir / f"{guide.slug}.md"
        out_path.write_text(content, encoding="utf-8")
        logger.info(f"Concept guide written to {out_path}")
        return out_path

    def rebuild_encyclopedia_readme(
        self,
        concepts: list[dict[str, Any]],
        glossary_terms: list[dict[str, Any]],
        queue: list[dict[str, Any]]
    ) -> Path:
        """Generates concepts/README.md with categorized encyclopedia index and Mini Sözlük."""
        self.concepts_dir.mkdir(parents=True, exist_ok=True)
        lines = [
            "# 🧠 AI Kavramlar Bilgi Bankası (Ansiklopedi)",
            "",
            f"> **Toplam Derin Rehber:** `{len(concepts)}` | **Mini Sözlük Terimi:** `{len(glossary_terms)}` | **Sıradaki Kuyruk:** `{len(queue)}` kavram  ",
            f"> 🌐 **İnteraktif Web Portalı (Arama & İlerleme Takibi):** [{GITHUB_PAGES_URL}]({GITHUB_PAGES_URL})",
            "",
            "Bu bilgi bankası, her gün **AI & Tech Daily Radar** hibrit öğrenme motoru tarafından tekrar etmeden otomatik olarak büyütülür. İstediğin bir kavramı hemen eklemek için GitHub Actions üzerinden **`Run workflow → mode: concept_only`** seçeneğini kullanabilirsin.",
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
            # Group by standard categories preserving order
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
        readme_path.write_text("\n".join(lines), encoding="utf-8")
        logger.info(f"Encyclopedia index updated at {readme_path}")
        return readme_path

    def sync_web_portal_data(
        self,
        concepts: list[dict[str, Any]],
        glossary_terms: list[dict[str, Any]],
        queue: list[dict[str, Any]],
        date_str: Optional[str] = None
    ) -> tuple[Path, Path]:
        """Writes docs/data/concepts.json and docs/data/glossary.json for GitHub Pages."""
        self.docs_data_dir.mkdir(parents=True, exist_ok=True)
        updated_at = date_str or datetime.now().strftime("%Y-%m-%d")

        concepts_payload = {
            "updated_at": updated_at,
            "total_concepts": len(concepts),
            "categories": list(CONCEPT_CATEGORIES),
            "concepts": concepts,
            "queue_preview": [
                {
                    "topic": q.get("topic", ""),
                    "category": q.get("category", "Model Mimarileri"),
                    "priority": q.get("priority", "normal")
                }
                for q in queue[:20]
            ]
        }

        glossary_payload = {
            "updated_at": updated_at,
            "total_terms": len(glossary_terms),
            "terms": glossary_terms
        }

        concepts_json = self.docs_data_dir / "concepts.json"
        glossary_json = self.docs_data_dir / "glossary.json"

        concepts_json.write_text(
            json.dumps(concepts_payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8"
        )
        glossary_json.write_text(
            json.dumps(glossary_payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8"
        )
        logger.info(f"Synced GitHub Pages portal data ({len(concepts)} concepts, {len(glossary_terms)} terms).")
        return concepts_json, glossary_json

    def publish_all(
        self,
        index_data: dict[str, Any],
        glossary_terms: list[dict[str, Any]],
        queue: list[dict[str, Any]],
        latest_guide: Optional[ConceptGuide] = None,
        date_str: Optional[str] = None
    ) -> Optional[Path]:
        """
        Writes/refreshes concept Markdown files, rebuilds concepts/README.md,
        and syncs JSON datasets for the GitHub Pages portal.
        """
        concepts = index_data.get("concepts", [])
        slug_map = index_data.get("slug_map", {})

        latest_path: Optional[Path] = None
        if latest_guide:
            latest_path = self.write_concept_file(latest_guide, slug_map=slug_map)

        # Ensure every indexed concept has an up-to-date Markdown page (refreshes cross-links!)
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
