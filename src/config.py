"""
Configuration module for AI & Tech Daily Radar (v4.0).
Centralizes paths, API endpoints, timeouts, heuristics, categories, and LLM configuration.
"""

import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"
README_PATH = BASE_DIR / "README.md"
DATA_DIR = BASE_DIR / "data"
CONCEPTS_DIR = BASE_DIR / "concepts"
DOCS_DIR = BASE_DIR / "docs"
DOCS_DATA_DIR = DOCS_DIR / "data"
CONCEPTS_INDEX_PATH = DATA_DIR / "concepts_index.json"
TOPIC_QUEUE_PATH = DATA_DIR / "topic_queue.json"
GLOSSARY_PATH = DATA_DIR / "glossary.json"
HEALTH_PATH = DATA_DIR / "health.json"

# Portal & Knowledge Engine Settings (v6.0)
GITHUB_PAGES_URL = "https://themuhammedguler.github.io/ai-tech-radar/"
GLOSSARY_DAILY_COUNT = 2
HEALTH_HISTORY_LIMIT = 30
GEMINI_MAX_RETRIES = 2
GEMINI_CONCEPT_MAX_TOKENS = 16384
CONCEPT_CATEGORIES = [
    "Model Mimarileri",
    "Ajanlar & Harness",
    "Protokoller & Araçlar",
    "Inference & Sistem",
    "Eğitim & Hizalama",
    "Veri & RAG",
    "Değerlendirme & Güvenlik"
]

# Network & HTTP Settings
CONNECT_TIMEOUT = 5.0    # Seconds to establish connection
READ_TIMEOUT = 25.0      # Seconds to wait for server response
DEFAULT_TIMEOUT = (CONNECT_TIMEOUT, READ_TIMEOUT)
GEMINI_TIMEOUT = (10.0, 90.0)  # Gives Gemini 3.5 Flash ample room to finish 16K Masterclass guides without dropping to fallback
MAX_RETRIES = 3
BACKOFF_FACTOR = 1.5
USER_AGENT = "AITechRadar/6.0 (+https://github.com/themuhammedguler/ai-tech-radar)"

# HackerNews Settings
HN_API_URL = "https://hn.algolia.com/api/v1/search"
HN_POOL_SIZE = 50        # Number of candidates fetched from front page
HN_TARGET_COUNT = 10     # Number of curated items in the final report
HN_MIN_POINTS = 10       # Minimum points required for non-boosted entries

# GitHub Trending Settings
GITHUB_SEARCH_URL = "https://api.github.com/search/repositories"
GITHUB_TARGET_COUNT = 5
GITHUB_TOKEN_ENV = "GITHUB_TOKEN"

# Hugging Face Settings
HUGGINGFACE_DAILY_PAPERS_URL = "https://huggingface.co/api/daily_papers"
HUGGINGFACE_TARGET_COUNT = 5

# ArXiv Settings (HTTPS enforced!)
ARXIV_API_URL = "https://export.arxiv.org/api/query"
ARXIV_CATEGORIES = ["cat:cs.AI", "cat:cs.LG", "cat:cs.CL"]
ARXIV_FETCH_COUNT = 10   # Fetch more to allow deduplication / verification
ARXIV_TARGET_COUNT = 5   # Target papers in the final report

# Gemini AI Synthesis Settings (Single Source of Truth — Gemini 3.5 Flash-Lite primary)
GEMINI_PRIMARY_MODEL = "gemini-3.5-flash-lite"
GEMINI_PREFERRED_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-flash-lite-latest",
    "gemini-3.5-flash",
    "gemini-flash-latest",
    "gemini-3.8-flash",
    "gemini-3.8-flash-lite",
    "gemini-3.0-flash"
]
GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_PRIMARY_MODEL}:generateContent"
GEMINI_FALLBACK_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-lite-latest:generateContent"
GEMINI_API_KEY_ENV = "GEMINI_API_KEY"

# Text Summarizer Settings
SUMMARY_MAX_CHARS = 380
SUMMARY_MIN_CHARS = 80
ARCHIVE_DISPLAY_DAYS = 7

# Stale / Archive Detection Settings
STALE_YEAR_TAG_PATTERN = r"[\(\[]\s*(19\d{2}|20\d{2})\s*[\)\]]"
STALE_URL_DATE_PATTERN = r"/(19\d{2}|20[0-2]\d)/(0[1-9]|1[0-2])/"
MAX_ALLOWED_ARTICLE_AGE_YEARS = 0  # Rejects articles tagged with previous years (with January rollover grace)
STALE_JANUARY_GRACE_DAYS = 30      # In January, allow previous year's December articles/tags without false rejections

# HackerNews Negative Filter Patterns (Exclude spam, obituaries, pure medical, politics, shopping, retro computing)
NEGATIVE_PATTERNS = [
    r"\bhas died\b", r"\bdies at\b", r"\bpassed away\b", r"\bobituary\b", r"\bdeath of\b",
    r"\bcancer\b", r"\bdentist\b", r"\bdentistry\b", r"\badhd\b", r"\bautism\b",
    r"\bdiet\b", r"\bweight loss\b", r"\bheart attack\b", r"\bdementia\b", r"\balzheimer\b",
    r"\btoddler\b", r"\bparenting\b", r"\bdivorce\b", r"\bdating\b", r"\bmarriage\b",
    r"\belection\b", r"\bsenate\b", r"\bpresident\b", r"\bcongress\b", r"\bdemocrat\b", r"\brepublican\b",
    r"\bis hiring\b", r"\bwho is hiring\b", r"\bwho wants to be hired\b", r"\bhiring:\b",
    # Commercial shopping deals
    r"\b(black friday|cyber monday|prime day)\b",
    # Retro computing / vintage OS nostalgia
    r"\b(retro computing|vintage computing|commodore 64|amiga os|atari st)\b",
    r"\b(windows 1\.[x\d]|windows 3\.[x\d]|windows 95|windows 98|windows me|ms-dos)\b",
    r"\b(30 years ago|20 years ago|in the 1990s|in the 1980s)\b"
]

# Exceptions: If any of these exist, do NOT eliminate even if a negative word matches
STRONG_TECH_EXCEPTIONS = [
    "ai", "llm", "cnn", "model", "models", "deep learning", "machine learning",
    "algorithm", "neural", "dataset", "biotech", "software", "robot", "robotics",
    "compute", "gpu", "inference"
]

# Verified Tech Domains that grant domain credibility bonus
TECH_DOMAINS = [
    "github.com", "arxiv.org", "huggingface.co", "eff.org", "cve.org",
    "blog.cloudflare.com", "go.dev", "rust-lang.org", "python.org", "kernel.org"
]

# Categorization and positive scoring dictionary
TECH_CATEGORIES = {
    "🤖 AI / ML": [
        "ai", "llm", "llms", "cnn", "cnns", "agent", "agents", "gpt", "gpt-4", "gpt-5", "model", "models", "neural", "deep learning", "machine learning",
        "weights", "transformer", "diffusion", "inference", "gpu", "cuda", "nvidia",
        "anthropic", "openai", "gemini", "mistral", "claude", "deepseek", "qwen", "llama",
        "opus", "fine-tuning", "rag", "embedding", "multimodal", "reasoning", "vision",
        "perplexity", "copilot"
    ],
    "🛡️ Güvenlik": [
        "security", "vulnerability", "cve", "exploit", "hack", "hacked", "cyber", "malware",
        "ransomware", "breach", "zero-day", "backdoor", "encryption", "auth", "phishing",
        "infected", "vm escape", "credential", "pwn", "xss", "csrf", "sqli", "ddos",
        "dos attack", "rce", "infosec", "privilege escalation", "reverse engineering"
    ],
    "💻 Yazılım & Geliştirme": [
        "software", "programming", "source code", "codebase", "clean code", "bytecode", "vscode",
        "coding", "developer", "open source", "open-source",
        "github", "rust", "python", "javascript", "typescript", "golang", "go 1.", "c++",
        "wasm", "webassembly", "database", "postgres", "sqlite", "redis", "compiler",
        "git", "api", "framework", "library", "testing", "frontend", "backend", "bare-metal",
        "uefi", "runtime", "gui", "ui framework"
    ],
    "⚙️ Sistem & Altyapı": [
        "linux", "kernel", "unix", "cpu", "chip", "semiconductor", "hardware", "server",
        "servers", "cloud", "docker", "kubernetes", "networking", "protocol", "http", "ssh",
        "microvm", "firecracker", "floppy", "storage", "quantum", "robotics", "robot",
        "architecture", "benchmark", "performance", "vm", "vms"
    ]
}
