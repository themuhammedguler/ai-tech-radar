"""
Shared resilient Google Gemini REST API client (v5.0).
Provides dynamic model discovery, automatic deprecation healing,
text generation, and strict JSON synthesis with zero extra SDK dependencies.
"""

import json
import os
import re
from typing import Any, Optional
import requests

from src.config import GEMINI_API_KEY_ENV, GEMINI_TIMEOUT
from src.logging_config import logger

# Preferred text/JSON generation models in priority order (fast, reliable models first)
PREFERRED_MODELS = [
    "gemini-3.5-flash",
    "gemini-flash-latest",
    "gemini-3.8-flash",
    "gemini-3.8-flash-lite",
    "gemini-3.0-flash",
    "gemini-2.5-flash",
    "gemini-2.0-flash"
]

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


class GeminiClient:
    """Resilient REST client for Google Gemini with dynamic discovery and auto-healing."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        timeout: tuple[float, float] = GEMINI_TIMEOUT
    ):
        self.api_key = api_key if api_key is not None else os.getenv(GEMINI_API_KEY_ENV)
        self.timeout = timeout
        self._discovered_model: Optional[str] = None
        self._candidate_models: list[str] = []

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def discover_active_model(self) -> Optional[str]:
        """Queries Google Gemini models API to find active text models supporting generateContent."""
        if not self.api_key:
            return None

        url = f"https://generativelanguage.googleapis.com/v1beta/models?key={self.api_key}"
        try:
            resp = requests.get(url, timeout=(5.0, 15.0))
            if resp.status_code == 200:
                data = resp.json()
                models = data.get("models", [])
                supported = [
                    m.get("name", "").replace("models/", "")
                    for m in models
                    if "generateContent" in m.get("supportedGenerationMethods", [])
                ]
                # Filter out specialized non-text models (tts, image, audio, etc.)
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
        """Sends a prompt to Gemini REST API and returns the raw text output."""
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
        # Ensure discovered model is tried first
        if self._discovered_model in candidate_models:
            candidate_models.remove(self._discovered_model)
            candidate_models.insert(0, self._discovered_model)

        i = 0
        while i < len(candidate_models):
            model_name = candidate_models[i]
            i += 1
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={self.api_key}"
            try:
                logger.info(f"Calling Gemini API ({model_name})...")
                resp = requests.post(url, json=payload, timeout=self.timeout)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        finish_reason = candidates[0].get("finishReason", "")
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if parts:
                            text = "".join(p.get("text", "") for p in parts if isinstance(p, dict) and not p.get("thought"))
                            if not text.strip():
                                text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
                            if finish_reason == "MAX_TOKENS":
                                logger.warning(f"Gemini ({model_name}) hit MAX_TOKENS (limit={max_output_tokens}).")
                            if text.strip():
                                self._discovered_model = model_name
                                return text
                else:
                    logger.warning(f"Gemini API ({model_name}) returned status {resp.status_code}")
                    m = re.search(r"Please update your code to use models/([a-zA-Z0-9\.\-]+)", resp.text)
                    if m:
                        suggested_model = m.group(1)
                        if suggested_model not in candidate_models:
                            logger.info(f"Auto-healing: dynamically injecting suggested model '{suggested_model}'")
                            candidate_models.insert(i, suggested_model)
            except Exception as e:
                logger.warning(f"Gemini API call failed on {model_name}: {e}")

        return None

    @staticmethod
    def parse_json_response(raw_text: str) -> Optional[dict[str, Any]]:
        """Safely parses a JSON object from LLM output, handling markdown fences and stray prose."""
        if not raw_text or not raw_text.strip():
            return None

        cleaned = raw_text.strip()

        # Strip ```json ... ``` or ``` ... ``` fences
        fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, re.IGNORECASE)
        if fence_match:
            cleaned = fence_match.group(1).strip()

        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

        # Fallback: locate outermost JSON object braces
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
            token_budget = max_output_tokens if attempt == 0 else max(max_output_tokens, 8192)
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
