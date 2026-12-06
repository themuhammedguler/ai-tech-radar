"""
AI Summarizer processor (v5.0).
Uses shared resilient GeminiClient to synthesize the day's 25 collected trends
into a crisp 3-bullet Turkish Executive Briefing (TL;DR).
"""

import re
from typing import Optional

from src.config import GEMINI_TIMEOUT
from src.logging_config import logger
from src.models import (
    ArxivPaper,
    ExecutiveBriefing,
    GithubRepoItem,
    HuggingFacePaperItem,
    TrendItem
)
from src.processors.gemini_client import GeminiClient, PREFERRED_MODELS


class AiSummarizer:
    """Generates structured daily executive briefings using Google Gemini API with auto-healing."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        timeout: tuple[float, float] = GEMINI_TIMEOUT,
        client: Optional[GeminiClient] = None
    ):
        self.client = client or GeminiClient(api_key=api_key, timeout=timeout)
        self.api_key = self.client.api_key
        self.timeout = self.client.timeout

    @property
    def _candidate_models(self) -> list[str]:
        return self.client._candidate_models

    @_candidate_models.setter
    def _candidate_models(self, value: list[str]) -> None:
        self.client._candidate_models = value

    def _discover_active_model(self) -> Optional[str]:
        """Delegates dynamic Gemini model discovery to shared GeminiClient."""
        return self.client.discover_active_model()

    def _build_prompt(
        self,
        hn_items: list[TrendItem],
        github_items: list[GithubRepoItem],
        hf_items: list[HuggingFacePaperItem],
        arxiv_items: list[ArxivPaper]
    ) -> str:
        """Constructs a compact context prompt summarizing all 25 trends."""
        lines = [
            "Bugün teknoloji ve yapay zeka dünyasında öne çıkan gelişmeler:\n",
            "### HackerNews:"
        ]
        for it in hn_items[:10]:
            lines.append(f"- {it.title} ({it.category})")

        lines.append("\n### GitHub Trending:")
        for gh in github_items[:5]:
            desc = f": {gh.description[:90]}" if gh.description else ""
            lines.append(f"- {gh.name} ({gh.language}){desc}")

        lines.append("\n### Hugging Face Popüler AI Makaleleri:")
        for hf in hf_items[:5]:
            lines.append(f"- {hf.title}")

        lines.append("\n### ArXiv Araştırmaları:")
        for ax in arxiv_items[:5]:
            lines.append(f"- {ax.title}")

        lines.append("""
GÖREV:
Bu verileri bir teknoloji analisti gözüyle sentezle ve Türkçe olarak tam 3 tematik madde halinde günlük yönetici brifingi (Executive TL;DR) oluştur.
Yalnızca güncel, taze ve çağdaş teknolojik gelişmeleri sentezle; geçmişe ait retrospektif veya nostaljik donanım/yazılım hilelerini brifinge dahil etme.
Her madde 1-2 akıcı ve bilgilendirici cümleden oluşmalıdır.

Format kesinlikle şu şekilde olmalıdır:
SEKTOR: [Teknoloji sektörü, büyük şirketler, güvenlik veya regülasyonlar hakkında sentez]
YAZILIM: [Açık kaynak projeleri, geliştirici araçları ve altyapı kütüphaneleri hakkında sentez]
ARASTIRMA: [Yapay zeka modelleri ve araştırma makaleleri hakkında sentez]
""")
        return "\n".join(lines)

    def _create_fallback_briefing(self, reason: str = "") -> ExecutiveBriefing:
        """Creates an algorithmic placeholder briefing when Gemini is not available."""
        disclaimer = f"*({reason})*" if reason else ""
        return ExecutiveBriefing(
            sector_events="Teknoloji sektörü ve pazarındaki güncel gelişmeler geliştirici platformlarında yoğun tartışma konusu oldu.",
            software_opensource="Açık kaynak dünyasında modern yazılım araçları ve yeni nesil sistem kütüphaneleri öne çıktı.",
            ai_research="Yapay zeka literatüründe ve Hugging Face topluluğunda otonom ajanlar ile model optimizasyonu odak noktası oldu.",
            generated_by_ai=False,
            disclaimer=disclaimer
        )

    def _call_gemini_api(self, prompt: str) -> Optional[str]:
        """Sends prompt to Gemini REST API via shared client."""
        return self.client.generate_text(prompt, temperature=0.2, max_output_tokens=2048)

    def synthesize(
        self,
        hn_items: list[TrendItem],
        github_items: list[GithubRepoItem],
        hf_items: list[HuggingFacePaperItem],
        arxiv_items: list[ArxivPaper]
    ) -> ExecutiveBriefing:
        """
        Synthesizes the day's signals into a 3-bullet Executive Briefing.

        Returns:
            ExecutiveBriefing instance (either AI-generated or graceful fallback).
        """
        prompt = self._build_prompt(hn_items, github_items, hf_items, arxiv_items)
        raw_text = self._call_gemini_api(prompt)

        if not raw_text:
            return self._create_fallback_briefing("AI özeti için GEMINI_API_KEY bekleniyor veya kota aşıldı")

        sektor_m = re.search(r"SEKTOR:\s*(.*?)(?=(?:YAZILIM:|ARASTIRMA:|\Z))", raw_text, re.DOTALL | re.IGNORECASE)
        yazilim_m = re.search(r"YAZILIM:\s*(.*?)(?=(?:ARASTIRMA:|SEKTOR:|\Z))", raw_text, re.DOTALL | re.IGNORECASE)
        arastirma_m = re.search(r"ARASTIRMA:\s*(.*?)(?=(?:SEKTOR:|YAZILIM:|\Z))", raw_text, re.DOTALL | re.IGNORECASE)

        sektor = sektor_m.group(1).strip() if sektor_m else ""
        yazilim = yazilim_m.group(1).strip() if yazilim_m else ""
        arastirma = arastirma_m.group(1).strip() if arastirma_m else ""

        if not (sektor or yazilim or arastirma):
            clean_lines = [l.strip("- *#") for l in raw_text.splitlines() if len(l.strip()) > 20]
            sektor = clean_lines[0] if len(clean_lines) > 0 else "Günün teknoloji gelişmeleri analiz edildi."
            yazilim = clean_lines[1] if len(clean_lines) > 1 else "Açık kaynak projelerinde hareketlilik sürdü."
            arastirma = clean_lines[2] if len(clean_lines) > 2 else "Yapay zeka araştırmalarında yeni modeller sunuldu."

        logger.info("Successfully synthesized Gemini AI Executive Briefing.")
        return ExecutiveBriefing(
            sector_events=sektor,
            software_opensource=yazilim,
            ai_research=arastirma,
            generated_by_ai=True
        )
