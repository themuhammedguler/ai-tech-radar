"""
Hybrid AI Concept Discovery & Learning Engine (v5.0).
Discovers unfamiliar, high-signal AI/ML engineering concepts from live daily trends
and a self-expanding curated curriculum queue, ensuring strict zero-repetition via
slug + alias tracking, and generates:
1. One deep practical engineering guide (ConceptGuide)
2. Two quick glossary terms from the day's trends (GlossaryTerm)
"""

from datetime import datetime
import json
from pathlib import Path
import re
from typing import Any, Optional

from src.config import (
    CONCEPT_CATEGORIES,
    CONCEPTS_INDEX_PATH,
    GLOSSARY_DAILY_COUNT,
    GLOSSARY_PATH,
    TOPIC_QUEUE_PATH
)
from src.logging_config import logger
from src.models import (
    ArxivPaper,
    ComparisonRow,
    ConceptGuide,
    GithubRepoItem,
    GlossaryTerm,
    HuggingFacePaperItem,
    LearningBundle,
    QuizQuestion,
    SourceStatus,
    TrendItem
)
from src.processors.gemini_client import GeminiClient


TURKISH_CHAR_MAP = str.maketrans({
    "ç": "c", "Ç": "c",
    "ğ": "g", "Ğ": "g",
    "ı": "i", "İ": "i",
    "ö": "o", "Ö": "o",
    "ş": "s", "Ş": "s",
    "ü": "u", "Ü": "u"
})


def normalize_slug(text: str) -> str:
    """
    Converts a concept name into a canonical lowercase hyphenated slug.
    Strips trailing parenthetical acronyms so 'Energy-Based Models (EBM)' -> 'energy-based-models'.
    """
    if not text:
        return ""
    # Remove parenthetical tags like (EBM), (MCP) for primary canonical slug
    base = re.sub(r"\([^)]*\)", "", text).strip()
    if not base:
        base = text.strip()
    transliterated = base.translate(TURKISH_CHAR_MAP).lower()
    slug = re.sub(r"[^a-z0-9]+", "-", transliterated).strip("-")
    return slug


def extract_aliases(text: str) -> list[str]:
    """Extracts normalized alias keys including full slug and any parenthetical acronyms."""
    aliases: list[str] = []
    primary = normalize_slug(text)
    if primary:
        aliases.append(primary)

    # Full text slug (including parenthetical text)
    full_slug = re.sub(r"[^a-z0-9]+", "-", text.translate(TURKISH_CHAR_MAP).lower()).strip("-")
    if full_slug and full_slug not in aliases:
        aliases.append(full_slug)

    # Parenthetical acronyms / alternate names, e.g. "(EBM)", "(SSM / Mamba)"
    for inner in re.findall(r"\(([^)]+)\)", text):
        for part in re.split(r"[/,|]", inner):
            part_slug = re.sub(r"[^a-z0-9]+", "-", part.translate(TURKISH_CHAR_MAP).lower()).strip("-")
            if part_slug and len(part_slug) >= 2 and part_slug not in aliases:
                aliases.append(part_slug)

    return aliases


def sanitize_mermaid(diagram: str) -> str:
    """Cleans LLM-generated Mermaid diagram syntax to ensure safe GitHub/Mermaid.js rendering."""
    if not diagram:
        return ""
    cleaned = diagram.strip()
    # Strip fenced code block wrappers if LLM included them
    fence_match = re.search(r"```(?:mermaid)?\s*([\s\S]*?)```", cleaned, re.IGNORECASE)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    # Ensure valid supported diagram header
    valid_starts = ("flowchart ", "graph ", "sequenceDiagram", "stateDiagram", "classDiagram")
    if not any(cleaned.startswith(prefix) for prefix in valid_starts):
        cleaned = f"flowchart TD\n{cleaned}"

    return cleaned


class ConceptEngine:
    """Hybrid discovery and generation engine for the AI Concepts Knowledge Base."""

    def __init__(
        self,
        gemini_client: Optional[GeminiClient] = None,
        index_path: Path = CONCEPTS_INDEX_PATH,
        queue_path: Path = TOPIC_QUEUE_PATH,
        glossary_path: Path = GLOSSARY_PATH
    ):
        self.client = gemini_client or GeminiClient()
        self.index_path = index_path
        self.queue_path = queue_path
        self.glossary_path = glossary_path

    # ------------------------------------------------------------------
    # State Persistence Helpers
    # ------------------------------------------------------------------

    def load_index(self) -> dict[str, Any]:
        """Loads concepts_index.json containing all learned concepts and alias map."""
        if not self.index_path.exists():
            return {"concepts": [], "slug_map": {}}
        try:
            data = json.loads(self.index_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data.setdefault("concepts", [])
                data.setdefault("slug_map", {})
                return data
        except (OSError, json.JSONDecodeError) as e:
            logger.warning(f"Could not read concepts index at {self.index_path}: {e}")
        return {"concepts": [], "slug_map": {}}

    def save_index(self, index_data: dict[str, Any]) -> None:
        """Persists concepts_index.json to disk."""
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self.index_path.write_text(
            json.dumps(index_data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8"
        )

    def load_queue(self) -> list[dict[str, Any]]:
        """Loads topic_queue.json backlog."""
        if not self.queue_path.exists():
            return []
        try:
            data = json.loads(self.queue_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("queue"), list):
                return data["queue"]
        except (OSError, json.JSONDecodeError) as e:
            logger.warning(f"Could not read topic queue at {self.queue_path}: {e}")
        return []

    def save_queue(self, queue: list[dict[str, Any]]) -> None:
        """Persists topic_queue.json to disk."""
        self.queue_path.parent.mkdir(parents=True, exist_ok=True)
        self.queue_path.write_text(
            json.dumps({"queue": queue}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8"
        )

    def load_glossary(self) -> list[dict[str, Any]]:
        """Loads glossary.json accumulated Mini Sözlük entries."""
        if not self.glossary_path.exists():
            return []
        try:
            data = json.loads(self.glossary_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("terms"), list):
                return data["terms"]
        except (OSError, json.JSONDecodeError) as e:
            logger.warning(f"Could not read glossary at {self.glossary_path}: {e}")
        return []

    def save_glossary(self, terms: list[dict[str, Any]]) -> None:
        """Persists glossary.json to disk."""
        self.glossary_path.parent.mkdir(parents=True, exist_ok=True)
        self.glossary_path.write_text(
            json.dumps({"terms": terms}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8"
        )

    # ------------------------------------------------------------------
    # Deduplication & Queue Management
    # ------------------------------------------------------------------

    def is_already_covered(self, topic: str, index_data: Optional[dict[str, Any]] = None) -> bool:
        """Checks if a topic or any of its aliases already exist in concepts_index.json."""
        idx = index_data if index_data is not None else self.load_index()
        slug_map = idx.get("slug_map", {})
        existing_slugs = {c.get("slug") for c in idx.get("concepts", []) if isinstance(c, dict)}

        for alias in extract_aliases(topic):
            if alias in existing_slugs or alias in slug_map:
                return True
        return False

    def register_concept(self, guide: ConceptGuide) -> None:
        """
        Records a newly generated ConceptGuide into concepts_index.json,
        removes it from topic_queue.json, and appends uncovered related concepts to the queue.
        """
        index_data = self.load_index()
        concepts: list[dict[str, Any]] = index_data.get("concepts", [])
        slug_map: dict[str, str] = index_data.get("slug_map", {})

        # Replace existing entry if same slug (e.g. forced regeneration), else insert at top
        concepts = [c for c in concepts if c.get("slug") != guide.slug]
        concepts.insert(0, guide.to_dict())

        # Register all aliases
        all_aliases = set(extract_aliases(guide.title))
        all_aliases.update(extract_aliases(guide.short_name))
        all_aliases.add(guide.slug)
        for alias_raw in guide.aliases:
            all_aliases.update(extract_aliases(alias_raw))
        for a in all_aliases:
            if a:
                slug_map[a] = guide.slug

        index_data["concepts"] = concepts
        index_data["slug_map"] = slug_map
        self.save_index(index_data)

        # Clean processed item from queue and enqueue newly discovered related concepts
        queue = self.load_queue()
        cleaned_queue = [
            entry for entry in queue
            if not self.is_already_covered(entry.get("topic", ""), index_data)
        ]

        queued_aliases: set[str] = set()
        for entry in cleaned_queue:
            queued_aliases.update(extract_aliases(entry.get("topic", "")))

        added_count = 0
        for rel in guide.related_concepts:
            rel_clean = rel.strip()
            if not rel_clean:
                continue
            rel_aliases = set(extract_aliases(rel_clean))
            if self.is_already_covered(rel_clean, index_data):
                continue
            if rel_aliases & queued_aliases:
                continue
            cleaned_queue.append({
                "topic": rel_clean,
                "category": guide.category,
                "priority": "normal",
                "added_by": f"related:{guide.slug}"
            })
            queued_aliases.update(rel_aliases)
            added_count += 1

        self.save_queue(cleaned_queue)
        if added_count:
            logger.info(f"Auto-expanded topic queue with {added_count} related concept(s) from '{guide.slug}'.")

    # ------------------------------------------------------------------
    # Hybrid Discovery
    # ------------------------------------------------------------------

    def discover_topic_from_trends(
        self,
        hn_items: list[TrendItem],
        github_items: list[GithubRepoItem],
        hf_items: list[HuggingFacePaperItem],
        arxiv_items: list[ArxivPaper],
        index_data: dict[str, Any]
    ) -> Optional[tuple[str, str, str]]:
        """
        Asks Gemini to extract 1 genuinely technical, uncovered AI/ML engineering concept
        from today's 25 trends. Returns (topic, category, context) or None.
        """
        if not self.client.is_configured:
            return None

        if not (hn_items or github_items or hf_items or arxiv_items):
            return None

        covered_list = [c.get("title", "") for c in index_data.get("concepts", [])[:60]]
        trend_lines: list[str] = []
        for it in hn_items[:10]:
            trend_lines.append(f"- [HN] {it.title}")
        for gh in github_items[:5]:
            trend_lines.append(f"- [GitHub] {gh.name}: {gh.description[:100]}")
        for hf in hf_items[:5]:
            trend_lines.append(f"- [HF Paper] {hf.title}")
        for ax in arxiv_items[:5]:
            trend_lines.append(f"- [ArXiv] {ax.title}")

        categories_str = ", ".join(CONCEPT_CATEGORIES)
        covered_str = ", ".join(covered_list) if covered_list else "(henüz yok)"

        prompt = f"""Aşağıda bugünün yapay zeka ve teknoloji gündemindeki 25 başlık yer alıyor:
{chr(10).join(trend_lines)}

DAHA ÖNCE İŞLENEN KAVRAMLAR (bunları ASLA tekrar seçme):
{covered_str}

GÖREV:
Bir yazılım mühendisinin muhtemelen adını yeni duyduğu veya derinlemesine bilmediği, öğretici ve kalıcı değeri olan TEK BİR somut AI/ML mühendislik kavramı, protokolü, mimarisi veya tekniği seç (örneğin: Speculative Decoding, Model Context Protocol, Energy-Based Models, Eval Harness, KV-Cache, World Models, RLVR vb.).
- Şirket dedikodusu, ürün lansman adı (örn. sadece "GPT-5" veya "Anthropic IPO") veya genel haber seçme; arkasındaki TEKNİK KAVRAMI seç.
- Eğer bugünkü listede kalıcı ve öğretici yeni bir teknik kavram yoksa `"found": false` dön.

Geçerli kategoriler: {categories_str}

Kesinlikle şu JSON formatında yanıt ver:
{{
  "found": true,
  "topic": "Kavramın İngilizce standart adı ve varsa kısaltması (örn. Speculative Decoding)",
  "category": "Geçerli kategorilerden biri",
  "source_context": "Bugünün gündeminde hangi haber/makale ile bağlantılı olduğu (1 kısa Türkçe cümle)"
}}
"""
        data = self.client.generate_json(prompt, temperature=0.2, max_output_tokens=1536)
        if not data or not data.get("found"):
            return None

        topic = str(data.get("topic", "")).strip()
        category = str(data.get("category", "Model Mimarileri")).strip()
        context = str(data.get("source_context", "Günün teknoloji trendlerinden keşfedildi.")).strip()

        if not topic or self.is_already_covered(topic, index_data):
            return None

        if category not in CONCEPT_CATEGORIES:
            category = "Model Mimarileri"

        return topic, category, context

    def select_next_topic(
        self,
        hn_items: list[TrendItem] | None = None,
        github_items: list[GithubRepoItem] | None = None,
        hf_items: list[HuggingFacePaperItem] | None = None,
        arxiv_items: list[ArxivPaper] | None = None,
        custom_topic: Optional[str] = None,
        force: bool = False
    ) -> Optional[tuple[str, str, str, str]]:
        """
        Determines the next concept to teach following hybrid priority:
        1. Explicit custom_topic ("Bunu Öğret")
        2. High-priority items in topic_queue.json
        3. Fresh technical concept discovered from today's 25 trends
        4. Next normal-priority item in topic_queue.json

        Returns:
            Tuple of (topic, category_hint, source_type, source_context) or None.
        """
        index_data = self.load_index()

        # Priority 1: Explicit on-demand topic
        if custom_topic and custom_topic.strip():
            clean_custom = custom_topic.strip()
            if not force and self.is_already_covered(clean_custom, index_data):
                logger.info(f"Custom topic '{clean_custom}' already exists in knowledge base; regenerating fresh version.")
            return clean_custom, "", "custom", "Kullanıcı isteği ('Bunu Öğret')"

        queue = self.load_queue()

        # Priority 2: High-priority queue items (e.g. user wishlist / EBM, MCP, Agent Harness)
        for entry in queue:
            topic = str(entry.get("topic", "")).strip()
            if entry.get("priority") == "high" and topic and not self.is_already_covered(topic, index_data):
                logger.info(f"Selected high-priority queued concept: {topic}")
                return (
                    topic,
                    str(entry.get("category", "")).strip(),
                    "curriculum",
                    "Öncelikli AI Öğrenme Kuyruğu"
                )

        # Priority 3: Live trend-driven concept discovery
        if hn_items or github_items or hf_items or arxiv_items:
            trend_pick = self.discover_topic_from_trends(
                hn_items=hn_items or [],
                github_items=github_items or [],
                hf_items=hf_items or [],
                arxiv_items=arxiv_items or [],
                index_data=index_data
            )
            if trend_pick:
                t_topic, t_cat, t_ctx = trend_pick
                logger.info(f"Discovered fresh concept from daily trends: {t_topic}")
                return t_topic, t_cat, "trend", t_ctx

        # Priority 4: Next uncovered item in curated / self-expanding queue
        for entry in queue:
            topic = str(entry.get("topic", "")).strip()
            if topic and not self.is_already_covered(topic, index_data):
                logger.info(f"Selected next concept from curriculum queue: {topic}")
                return (
                    topic,
                    str(entry.get("category", "")).strip(),
                    "curriculum",
                    "AI Bilgi Haritası Kuyruğu"
                )

        logger.warning("No uncovered concepts available in trends or topic queue.")
        return None

    # ------------------------------------------------------------------
    # Deep Concept Guide & Mini Glossary Generation
    # ------------------------------------------------------------------

    def generate_concept_guide(
        self,
        topic: str,
        category_hint: str = "",
        source_type: str = "curriculum",
        source_context: str = "",
        date_str: Optional[str] = None
    ) -> Optional[ConceptGuide]:
        """Generates a practical AI Engineer deep-dive guide in Turkish via Gemini JSON mode."""
        if not self.client.is_configured:
            logger.info("GEMINI_API_KEY not configured; skipping concept guide generation.")
            return None

        target_date = date_str or datetime.now().strftime("%Y-%m-%d")
        categories_str = ", ".join(CONCEPT_CATEGORIES)
        cat_instruction = f"Önerilen kategori: {category_hint}." if category_hint else ""

        prompt = f"""Sen kıdemli bir AI Sistem Mühendisi ve teknik eğitmensin.
Hedef okuyucun: Yazılım mühendisliği / kodlama bilen ama bu spesifik AI kavramını hiç duymamış veya pratikte nasıl çalıştığını merak eden bir geliştirici ("Software Engineer -> AI Engineer" seviyesi).

ÖĞRETİLECEK KAVRAM: {topic}
BAĞLAM: {source_context or "AI Mühendislik Bilgi Bankası"}
{cat_instruction}

KURALLAR:
1. Anlatım dili akıcı, net ve öğretici TÜRKÇE olacak; ancak standart teknik terimleri (ör. Energy Function, KV-Cache, Tool Calling, Harness, Attention, Latency vb.) orijinal İngilizce haliyle koru.
2. Gereksiz akademik denklem yığınına boğma; önce çok net bir zihinsel model (analoji) kur, ardından mühendislik mimarisini ve pratikte nasıl yapıldığını/kullanıldığını göster.
3. `mermaid_diagram` alanında SADECE geçerli bir `flowchart TD` veya `flowchart LR` diyagramı üret. Node etiketlerinde parantez/özel karakter varsa mutlaka çift tırnak kullan (örn. `A["Model (LLM)"] --> B["Enerji Skoru"]`). HTML etiketi kullanma.
4. `how_to_code` alanında bu kavramın nasıl çalıştığını veya nasıl entegre edildiğini gösteren temiz, kısa (15-35 satır), açıklamalı bir Python veya JSON örneği yaz.
5. `comparisons` alanında en az 2, en fazla 3 somut alternatifle karşılaştırma yap (örn. EBM vs Autoregressive/Diffusion; MCP vs klasik REST/Function Calling).
6. `quiz` alanında okuyucunun gerçekten anlayıp anlamadığını ölçen 2 adet düşündürücü soru ve kısa-net cevap yaz.
7. `related_concepts` alanında bu kavramı öğrenen birinin sırada öğrenmesi gereken 3 adet spesifik İngilizce AI/ML kavram adı ver (örn. "Contrastive Divergence", "Langevin Dynamics", "Flow Matching").

Geçerli kategoriler: {categories_str}
Geçerli zorluk seviyeleri: "Temel", "Orta", "İleri"

Kesinlikle aşağıdaki JSON şemasında yanıt ver:
{{
  "title": "Kavramın Tam Başlığı (örn. Energy-Based Models (EBM))",
  "short_name": "Kısa Ad (örn. EBM)",
  "category": "Geçerli kategorilerden biri",
  "difficulty": "Temel | Orta | İleri",
  "one_liner": "Kavramı tek bir net cümlede özetleyen tanım",
  "analogy": "Hiç bilmeyen birine kavramı anında hissettiren günlük hayat veya yazılım analojisi (1 paragraf)",
  "technical_explanation": "Arka planda nasıl çalıştığını anlatan net mühendislik açıklaması (2 paragraf, boş satırla ayrılmış)",
  "why_it_matters": "Hangi somut problemi çözdüğü ve bugün neden önemli olduğu (1 paragraf)",
  "comparisons": [
    {{
      "alternative": "Karşılaştırılan yöntem/teknoloji",
      "difference": "Temel mimari veya pratik farkı",
      "when_to_choose": "Ne zaman hangisi seçilmeli?"
    }}
  ],
  "mermaid_diagram": "flowchart LR\\n  A[\\"Girdi\\"] --> B[\\"İşlem\\"]",
  "how_to_code_lang": "python",
  "how_to_code": "# Pratik ve anlaşılır kod veya konfigürasyon örneği",
  "how_to_explanation": "Yukarıdaki kodun/örneğin adım adım ne yaptığını anlatan kısa açıklama",
  "real_world_uses": [
    "Gerçek kullanım senaryosu 1",
    "Gerçek kullanım senaryosu 2",
    "Gerçek kullanım senaryosu 3"
  ],
  "when_not_to_use": [
    "Bu yaklaşımın yanlış veya aşırı olacağı durum 1",
    "Kısıt veya dezavantaj 2"
  ],
  "quiz": [
    {{
      "question": "Soru 1?",
      "answer": "Net ve öğretici cevap 1."
    }},
    {{
      "question": "Soru 2?",
      "answer": "Net ve öğretici cevap 2."
    }}
  ],
  "related_concepts": ["Kavram 1", "Kavram 2", "Kavram 3"],
  "aliases": ["kısaltma veya eşanlamlı 1", "eşanlamlı 2"]
}}
"""
        data = self.client.generate_json(prompt, temperature=0.3, max_output_tokens=8192)
        if not data:
            logger.warning(f"Gemini returned empty/invalid JSON for concept '{topic}'.")
            return None

        title = str(data.get("title") or topic).strip()
        slug = normalize_slug(title) or normalize_slug(topic)
        if not slug:
            logger.warning(f"Could not compute valid slug for concept '{topic}'.")
            return None

        category = str(data.get("category") or category_hint or "Model Mimarileri").strip()
        if category not in CONCEPT_CATEGORIES:
            category = category_hint if category_hint in CONCEPT_CATEGORIES else "Model Mimarileri"

        difficulty = str(data.get("difficulty") or "Orta").strip()
        if difficulty not in ("Temel", "Orta", "İleri"):
            difficulty = "Orta"

        comparisons = [
            ComparisonRow(
                alternative=str(c.get("alternative", "")).strip(),
                difference=str(c.get("difference", "")).strip(),
                when_to_choose=str(c.get("when_to_choose", "")).strip()
            )
            for c in (data.get("comparisons") or [])
            if isinstance(c, dict) and c.get("alternative")
        ]

        quiz = [
            QuizQuestion(
                question=str(q.get("question", "")).strip(),
                answer=str(q.get("answer", "")).strip()
            )
            for q in (data.get("quiz") or [])
            if isinstance(q, dict) and q.get("question") and q.get("answer")
        ]

        try:
            guide = ConceptGuide(
                slug=slug,
                title=title,
                short_name=str(data.get("short_name") or title).strip(),
                category=category,
                difficulty=difficulty,
                created_date=target_date,
                source_type=source_type,
                source_context=source_context,
                one_liner=str(data.get("one_liner") or "").strip(),
                analogy=str(data.get("analogy") or "").strip(),
                technical_explanation=str(data.get("technical_explanation") or "").strip(),
                why_it_matters=str(data.get("why_it_matters") or "").strip(),
                comparisons=comparisons,
                mermaid_diagram=sanitize_mermaid(str(data.get("mermaid_diagram") or "")),
                how_to_code_lang=str(data.get("how_to_code_lang") or "python").strip() or "python",
                how_to_code=str(data.get("how_to_code") or "").strip(),
                how_to_explanation=str(data.get("how_to_explanation") or "").strip(),
                real_world_uses=[str(x).strip() for x in (data.get("real_world_uses") or []) if str(x).strip()],
                when_not_to_use=[str(x).strip() for x in (data.get("when_not_to_use") or []) if str(x).strip()],
                quiz=quiz,
                related_concepts=[str(x).strip() for x in (data.get("related_concepts") or []) if str(x).strip()],
                aliases=[str(x).strip() for x in (data.get("aliases") or []) if str(x).strip()]
            )
            logger.info(f"Successfully generated deep engineering guide for '{guide.title}' ({guide.slug}).")
            return guide
        except ValueError as e:
            logger.warning(f"Validation failed for generated ConceptGuide '{topic}': {e}")
            return None

    def generate_daily_glossary(
        self,
        hn_items: list[TrendItem],
        github_items: list[GithubRepoItem],
        hf_items: list[HuggingFacePaperItem],
        arxiv_items: list[ArxivPaper],
        date_str: Optional[str] = None,
        exclude_slugs: Optional[set[str]] = None,
        count: int = GLOSSARY_DAILY_COUNT
    ) -> list[GlossaryTerm]:
        """Extracts 2 quick technical glossary terms from today's 25 trends and appends to glossary.json."""
        if not self.client.is_configured or count <= 0:
            return []
        if not (hn_items or github_items or hf_items or arxiv_items):
            return []

        target_date = date_str or datetime.now().strftime("%Y-%m-%d")
        existing_glossary = self.load_glossary()
        known_slugs = {t.get("slug", "") for t in existing_glossary if isinstance(t, dict)}
        if exclude_slugs:
            known_slugs.update(exclude_slugs)

        trend_lines: list[str] = []
        for it in hn_items[:10]:
            trend_lines.append(f"- {it.title}")
        for gh in github_items[:5]:
            trend_lines.append(f"- {gh.name}: {gh.description[:80]}")
        for hf in hf_items[:5]:
            trend_lines.append(f"- {hf.title}")
        for ax in arxiv_items[:5]:
            trend_lines.append(f"- {ax.title}")

        known_terms_preview = [t.get("term", "") for t in existing_glossary[:40]]
        categories_str = ", ".join(CONCEPT_CATEGORIES)

        prompt = f"""Aşağıda bugünün teknoloji ve yapay zeka gündemindeki başlıklar yer alıyor:
{chr(10).join(trend_lines)}

DAHA ÖNCE SÖZLÜĞE EKLENEN TERİMLER (tekrar etme):
{", ".join(known_terms_preview) if known_terms_preview else "(henüz yok)"}

GÖREV:
Bugünkü başlıklarda geçen veya doğrudan ilişkili olan, bir yazılım geliştiricinin hızlıca öğrenmesi gereken tam {count} adet somut teknik AI/yazılım terimi seç ve her biri için 1 kısa paragraflık Türkçe 'Mini Sözlük' tanımı oluştur.

Geçerli kategoriler: {categories_str}

Kesinlikle şu JSON formatında yanıt ver:
{{
  "terms": [
    {{
      "term": "Terim Adı (örn. Quantization)",
      "category": "Geçerli kategorilerden biri",
      "definition": "Terimin ne olduğunu ve ne işe yaradığını anlatan akıcı 2-3 cümlelik Türkçe açıklama.",
      "example": "Tek cümlelik somut kullanım veya gerçek dünya örneği."
    }}
  ]
}}
"""
        data = self.client.generate_json(prompt, temperature=0.25, max_output_tokens=2048)
        if not data or not isinstance(data.get("terms"), list):
            return []

        new_terms: list[GlossaryTerm] = []
        for raw in data["terms"]:
            if not isinstance(raw, dict):
                continue
            term_name = str(raw.get("term", "")).strip()
            term_slug = normalize_slug(term_name)
            definition = str(raw.get("definition", "")).strip()
            example = str(raw.get("example", "")).strip()
            category = str(raw.get("category", "Model Mimarileri")).strip()
            if category not in CONCEPT_CATEGORIES:
                category = "Model Mimarileri"

            if not term_name or not term_slug or not definition or term_slug in known_slugs:
                continue

            try:
                g_term = GlossaryTerm(
                    term=term_name,
                    slug=term_slug,
                    category=category,
                    definition=definition,
                    example=example,
                    date_str=target_date
                )
                new_terms.append(g_term)
                known_slugs.add(term_slug)
                if len(new_terms) >= count:
                    break
            except ValueError as e:
                logger.warning(f"Skipping invalid glossary term '{term_name}': {e}")

        if new_terms:
            updated_glossary = [t.to_dict() for t in new_terms] + existing_glossary
            self.save_glossary(updated_glossary)
            logger.info(f"Added {len(new_terms)} new Mini Sözlük terms to glossary.")

        return new_terms

    def run_learning_cycle(
        self,
        date_str: Optional[str] = None,
        hn_items: list[TrendItem] | None = None,
        github_items: list[GithubRepoItem] | None = None,
        hf_items: list[HuggingFacePaperItem] | None = None,
        arxiv_items: list[ArxivPaper] | None = None,
        custom_topic: Optional[str] = None,
        include_glossary: bool = True
    ) -> LearningBundle:
        """
        Executes a full learning cycle: selects & generates 1 deep ConceptGuide
        plus up to 2 daily Mini Sözlük GlossaryTerms.
        """
        if not self.client.is_configured:
            logger.info("GEMINI_API_KEY not found. Skipping AI Concept Learning Engine.")
            return LearningBundle(status=SourceStatus.SKIPPED)

        target_date = date_str or datetime.now().strftime("%Y-%m-%d")

        selected = self.select_next_topic(
            hn_items=hn_items,
            github_items=github_items,
            hf_items=hf_items,
            arxiv_items=arxiv_items,
            custom_topic=custom_topic
        )

        guide: Optional[ConceptGuide] = None
        if selected:
            topic, cat_hint, src_type, src_ctx = selected
            guide = self.generate_concept_guide(
                topic=topic,
                category_hint=cat_hint,
                source_type=src_type,
                source_context=src_ctx,
                date_str=target_date
            )
            if guide:
                self.register_concept(guide)

        glossary_terms: list[GlossaryTerm] = []
        if include_glossary and (hn_items or github_items or hf_items or arxiv_items):
            exclude = {guide.slug} if guide else set()
            glossary_terms = self.generate_daily_glossary(
                hn_items=hn_items or [],
                github_items=github_items or [],
                hf_items=hf_items or [],
                arxiv_items=arxiv_items or [],
                date_str=target_date,
                exclude_slugs=exclude
            )

        if guide and glossary_terms:
            status = SourceStatus.SUCCESS
        elif guide or glossary_terms:
            status = SourceStatus.DEGRADED if include_glossary and (hn_items or arxiv_items) else SourceStatus.SUCCESS
        else:
            status = SourceStatus.FAILED

        return LearningBundle(
            concept=guide,
            glossary_terms=glossary_terms,
            status=status
        )
