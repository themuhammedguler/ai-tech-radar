"""
Unit tests for AiSummarizer (Gemini Flash integration and graceful fallback).
"""

from unittest.mock import MagicMock
from src.processors.ai_summarizer import AiSummarizer
from src.models import (
    ArxivPaper,
    GithubRepoItem,
    HuggingFacePaperItem,
    TrendItem
)


def test_ai_summarizer_graceful_fallback_when_no_api_key():
    summarizer = AiSummarizer(api_key=None)
    briefing = summarizer.synthesize(
        hn_items=[],
        github_items=[],
        hf_items=[],
        arxiv_items=[]
    )
    assert not briefing.generated_by_ai
    assert "GEMINI_API_KEY" in briefing.disclaimer
    assert "sektör" in briefing.sector_events.lower()
    assert "yazılım" in briefing.software_opensource.lower()
    assert "yapay zeka" in briefing.ai_research.lower()


def test_ai_summarizer_parses_gemini_response():
    summarizer = AiSummarizer(api_key="mock_key")
    mock_llm_text = """
SEKTOR: Yapay zeka regülasyonları ve donanım ihracat kısıtlamaları teknoloji devlerinde strateji değişikliklerine yol açtı.
YAZILIM: Rust tabanlı CLI araçları ve yeni JavaScript runtime'ları açık kaynak geliştiricileri arasında rekor yıldız topladı.
ARASTIRMA: Otonom ajanlar için sentetik veri sentezi ve difüzyon tabanlı robotik kontrol makaleleri öne çıktı.
"""
    summarizer._call_gemini_api = MagicMock(return_value=mock_llm_text)

    hn = [TrendItem(title="Tech News", url="https://hn.com", hn_url="https://hn.com", points=100, comments=20)]
    gh = [GithubRepoItem(name="repo", url="https://github.com/r", description="d", language="Rust", stars=10, forks=2)]
    hf = [HuggingFacePaperItem(title="HF Paper", url="https://hf.co/p", authors="A", upvotes=5, num_comments=1, summary="s")]
    ax = [ArxivPaper(title="Arxiv Paper", summary="s", link="https://arxiv.org/1", authors="A")]

    briefing = summarizer.synthesize(hn, gh, hf, ax)
    assert briefing.generated_by_ai is True
    assert "regülasyonları" in briefing.sector_events
    assert "Rust" in briefing.software_opensource
    assert "Otonom ajanlar" in briefing.ai_research


def test_ai_summarizer_discover_active_model(monkeypatch):
    summarizer = AiSummarizer(api_key="mock_key")
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "models": [
            {"name": "models/gemini-1.0-pro", "supportedGenerationMethods": ["generateContent"]},
            {"name": "models/gemini-3.8-flash", "supportedGenerationMethods": ["generateContent"]},
            {"name": "models/text-embedding-004", "supportedGenerationMethods": ["embedContent"]}
        ]
    }
    captured = {}

    def fake_get(url, headers=None, timeout=None):
        captured["url"] = url
        captured["headers"] = headers
        return mock_resp

    monkeypatch.setattr("requests.get", fake_get)

    discovered = summarizer._discover_active_model()
    assert discovered == "gemini-3.8-flash"
    assert "gemini-3.8-flash" in summarizer._candidate_models
    # Security check: API key must be in x-goog-api-key header, NEVER in URL query string
    assert "mock_key" not in captured["url"]
    assert captured["headers"]["x-goog-api-key"] == "mock_key"


def test_gemini_client_retries_on_503_with_header_auth(monkeypatch):
    from src.processors.gemini_client import GeminiClient

    calls = {"count": 0, "headers": None, "url": None}

    def fake_post(url, json=None, headers=None, timeout=None):
        calls["count"] += 1
        calls["url"] = url
        calls["headers"] = headers
        resp = MagicMock()
        if calls["count"] == 1:
            resp.status_code = 503
            resp.text = "Service Unavailable"
            return resp
        resp.status_code = 200
        resp.json.return_value = {
            "candidates": [{"content": {"parts": [{"text": "Recovered response"}]}}]
        }
        return resp

    monkeypatch.setattr("requests.post", fake_post)
    client = GeminiClient(api_key="secret_test_key", max_retries=2, sleep_fn=lambda _: None)
    client._discovered_model = "gemini-3.5-flash"
    client._candidate_models = ["gemini-3.5-flash"]

    out = client.generate_text("Hello")
    assert out == "Recovered response"
    assert calls["count"] == 2
    assert "secret_test_key" not in calls["url"]
    assert calls["headers"]["x-goog-api-key"] == "secret_test_key"
    assert client.last_model_used == "gemini-3.5-flash"
