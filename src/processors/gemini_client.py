"""
Shared resilient Google Gemini REST API client (v6.0 Hardened).
Provides:
- Secure `x-goog-api-key` HTTP header authentication (never leaks key in URLs/logs)
- Dynamic model discovery excluding non-text/TTS/image models
- Exponential backoff retry on transient HTTP 429 / 503 responses
- Automatic deprecation healing and robust JSON response parsing
- Execution latency & model telemetry for HealthTracker
"""

import json
import os
import re
import time
from typing import Any, Callable, Optional
import requests

from src.config import (
    GEMINI_API_KEY_ENV,
    GEMINI_MAX_RETRIES,
    GEMINI_PREFERRED_MODELS,
    GEMINI_TIMEOUT
)
from src.logging_config import logger

# Preferred text/JSON generation models in priority order (sourced from config.py — Gemini 3.5 Flash primary)
PREFERRED_MODELS = list(GEMINI_PREFERRED_MODELS)

# Non-text / specialized models to skip during auto-discovery
EXCLUDED_MODEL_SUBSTRINGS = (
    "tts",
    "image",
    "audio",
    "embedding",
    "aqa",
    "imagen",
    "veo",
    "robotics",
    "computer-use"
)

TRANSIENT_STATUS_CODES = {429, 500, 502, 503, 504}


class GeminiClient:
    """Resilient REST client for Google Gemini with header auth, retry backoff, and auto-healing."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        timeout: tuple[float, float] = GEMINI_TIMEOUT,
        max_retries: int = GEMINI_MAX_RETRIES,
        sleep_fn: Callable[[float], None] = time.sleep
    ):
        self.api_key = api_key if api_key is not None else os.getenv(GEMINI_API_KEY_ENV)
        self.timeout = timeout
        self.max_retries = max_retries
        self.sleep_fn = sleep_fn
        self._discovered_model: Optional[str] = None
        self._candidate_models: list[str] = []
        self.last_model_used: str = ""
        self.last_latency_ms: int = 0

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def _auth_headers(self) -> dict[str, str]:
        """Builds secure HTTP headers with x-goog-api-key (keeps API key out of URLs/logs)."""
        return {
            "x-goog-api-key": self.api_key or "",
            "Content-Type": "application/json"
        }

    def discover_active_model(self) -> Optional[str]:
        """Queries Google Gemini models API to find active text models supporting generateContent."""
        if not self.api_key:
            return None

        url = "https://generativelanguage.googleapis.com/v1beta/models"
        try:
            resp = requests.get(url, headers=self._auth_headers(), timeout=(5.0, 15.0))
            if resp.status_code == 200:
                data = resp.json()
                models = data.get("models", [])
                supported = [
                    m.get("name", "").replace("models/", "")
                    for m in models
                    if "generateContent" in m.get("supportedGenerationMethods", [])
                ]
                text_models = [
                    m_name for m_name in supported
                    if not any(excl in m_name.lower() for excl in EXCLUDED_MODEL_SUBSTRINGS)
                ]
                pool = text_models or supported

                ordered = [pref for pref in PREFERRED_MODELS if pref in pool]
                for m_name in pool:
                    if "flash" in m_name.lower() and m_name not in ordered:
                        ordered.append(m_name)
                for m_name in pool:
                    if m_name not in ordered:
                        ordered.append(m_name)

                if ordered:
                    self._candidate_models = ordered
                    selected = ordered[0]
                    logger.info(f"Discovered active Gemini models: {ordered[:4]} (selected: {selected})")
                    return selected
            else:
                logger.warning(f"Could not discover Gemini models (status {resp.status_code})")
        except Exception as e:
            logger.warning(f"Error querying Gemini models list: {e}")

        self._candidate_models = list(PREFERRED_MODELS)
        return PREFERRED_MODELS[0]

    def generate_text(
        self,
        prompt: str,
        temperature: float = 0.2,
        max_output_tokens: int = 600,
        response_mime_type: Optional[str] = None
    ) -> Optional[str]:
        """Sends a prompt to Gemini REST API with header auth and 429/503 backoff retry."""
        if not self.api_key:
            logger.info("GEMINI_API_KEY not found in environment. Skipping LLM call.")
            return None

        if not self._discovered_model:
            self._discovered_model = self.discover_active_model() or PREFERRED_MODELS[0]

        gen_config: dict[str, Any] = {
            "temperature": temperature,
            "maxOutputTokens": max_output_tokens
        }
        if response_mime_type:
            gen_config["responseMimeType"] = response_mime_type

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": gen_config
        }

        candidate_models = list(self._candidate_models or [self._discovered_model] or PREFERRED_MODELS)
        if self._discovered_model in candidate_models:
            candidate_models.remove(self._discovered_model)
            candidate_models.insert(0, self._discovered_model)

        headers = self._auth_headers()
        i = 0
        while i < len(candidate_models):
            model_name = candidate_models[i]
            i += 1
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"

            for attempt in range(self.max_retries + 1):
                t0 = time.monotonic()
                try:
                    logger.info(
                        f"Calling Gemini API ({model_name})"
                        + (f" [retry {attempt}/{self.max_retries}]" if attempt > 0 else "...")
                    )
                    resp = requests.post(url, json=payload, headers=headers, timeout=self.timeout)
                    elapsed_ms = int((time.monotonic() - t0) * 1000)

                    if resp.status_code == 200:
                        data = resp.json()
                        resolved_version = str(data.get("modelVersion") or "").strip()
                        candidates = data.get("candidates", [])
                        if candidates:
                            finish_reason = candidates[0].get("finishReason", "")
                            parts = candidates[0].get("content", {}).get("parts", [])
                            if parts:
                                text = "".join(
                                    p.get("text", "")
                                    for p in parts
                                    if isinstance(p, dict) and not p.get("thought")
                                )
                                if not text.strip():
                                    text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
                                if finish_reason == "MAX_TOKENS":
                                    logger.warning(f"Gemini ({model_name}) hit MAX_TOKENS (limit={max_output_tokens}).")
                                if text.strip():
                                    self._discovered_model = model_name
                                    self.last_model_used = resolved_version or model_name
                                    self.last_latency_ms = elapsed_ms
                                    if resolved_version and resolved_version != model_name:
                                        logger.info(
                                            f"Gemini response fulfilled by '{model_name}' "
                                            f"(resolved modelVersion: {resolved_version}, {elapsed_ms}ms)."
                                        )
                                    return text
                        break

                    logger.warning(f"Gemini API ({model_name}) returned status {resp.status_code}")

                    # Auto-heal deprecation hint immediately
                    m = re.search(r"Please update your code to use models/([a-zA-Z0-9\.\-]+)", resp.text)
                    if m:
                        suggested_model = m.group(1)
                        if suggested_model not in candidate_models:
                            logger.info(f"Auto-healing: dynamically injecting suggested model '{suggested_model}'")
                            candidate_models.insert(i, suggested_model)
                        break

                    # Retry transient 429/503/5xx with exponential backoff before switching models
                    if resp.status_code in TRANSIENT_STATUS_CODES and attempt < self.max_retries:
                        backoff = 2.0 * (2 ** attempt)
                        logger.info(f"Transient HTTP {resp.status_code} on {model_name}; retrying in {backoff:.0f}s...")
                        self.sleep_fn(backoff)
                        continue
                    break

                except requests.Timeout as e:
                    # Do not burn 3x timeout on a stalled model — fail over immediately to next candidate
                    logger.warning(f"Gemini API timed out on {model_name}; failing over immediately: {e}")
                    break
                except requests.RequestException as e:
                    logger.warning(f"Gemini API call failed on {model_name}: {e}")
                    if attempt < self.max_retries:
                        backoff = 2.0 * (2 ** attempt)
                        self.sleep_fn(backoff)
                        continue
                    break
                except Exception as e:
                    logger.warning(f"Unexpected error calling Gemini on {model_name}: {e}")
                    break

        return None

    @staticmethod
    def parse_json_response(raw_text: str) -> Optional[dict[str, Any]]:
        """Safely parses a JSON object from LLM output, handling markdown fences and stray prose."""
        if not raw_text or not raw_text.strip():
            return None

        cleaned = raw_text.strip()

        fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, re.IGNORECASE)
        if fence_match:
            cleaned = fence_match.group(1).strip()

        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                parsed = json.loads(cleaned[start:end + 1])
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse JSON payload from Gemini response: {e}")

        return None

    def generate_json(
        self,
        prompt: str,
        temperature: float = 0.25,
        max_output_tokens: int = 8192
    ) -> Optional[dict[str, Any]]:
        """Calls Gemini in JSON mode with automatic retry if output is truncated/malformed."""
        for attempt in range(2):
            token_budget = max_output_tokens if attempt == 0 else max(max_output_tokens, 16384)
            raw = self.generate_text(
                prompt=prompt,
                temperature=temperature,
                max_output_tokens=token_budget,
                response_mime_type="application/json"
            )
            if not raw:
                return None
            parsed = self.parse_json_response(raw)
            if parsed is not None:
                return parsed
            logger.warning(f"Retrying Gemini JSON generation (attempt {attempt + 1}/2)...")
        return None
