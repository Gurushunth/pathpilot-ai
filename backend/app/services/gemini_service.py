import json
import logging
from pathlib import Path
from typing import Any, Callable, Optional, Type, TypeVar

from pydantic import BaseModel

from app.config import get_settings

logger = logging.getLogger(__name__)
PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
T = TypeVar("T", bound=BaseModel)


class GeminiService:
    """Clean service wrapper for Google Gemini API with prompt templates, JSON validation, and graceful fallback."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._client = None

    @property
    def is_configured(self) -> bool:
        key = (self.settings.gemini_api_key or "").strip()
        return bool(key) and "your_gemini_api_key" not in key.lower()

    def _get_client(self):
        if not self.is_configured:
            return None
        if self._client is None:
            from google import genai

            self._client = genai.Client(api_key=self.settings.gemini_api_key.strip())
        return self._client

    def load_prompt(self, template_name: str, **kwargs: Any) -> str:
        path = PROMPTS_DIR / f"{template_name}.txt"
        raw = path.read_text(encoding="utf-8")
        return raw.format(**kwargs)

    def generate_json(
        self,
        prompt: str,
        schema_cls: Type[T],
        fallback_fn: Callable[[], dict[str, Any]],
    ) -> tuple[T, str]:
        """Call Gemini requesting structured JSON and validate with Pydantic.
        Falls back cleanly on missing API key, network errors, or invalid output.
        Returns (validated_model, source_label).
        """
        client = self._get_client()
        if client is not None:
            try:
                from google.genai import types

                response = client.models.generate_content(
                    model=self.settings.gemini_model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.3,
                    ),
                )
                text = (response.text or "").strip()
                if text.startswith("```"):
                    text = text.strip("`")
                    if text.startswith("json"):
                        text = text[4:].strip()
                data = json.loads(text)
                validated = schema_cls.model_validate(data)
                return validated, f"gemini:{self.settings.gemini_model}"
            except Exception as exc:
                logger.warning("Gemini call failed, using deterministic fallback: %s", exc)

        fallback_data = fallback_fn()
        validated = schema_cls.model_validate(fallback_data)
        return validated, "local-fallback"


gemini_service = GeminiService()
