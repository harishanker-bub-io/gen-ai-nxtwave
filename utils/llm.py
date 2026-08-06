from __future__ import annotations

import json
from typing import Protocol, TypeVar

from pydantic import BaseModel, ValidationError

from config import GEMINI_API_KEY, GEMINI_MODEL


ModelT = TypeVar("ModelT", bound=BaseModel)


class TextLLM(Protocol):
    def generate_text(self, prompt: str) -> str:
        ...


class StructuredLLM(Protocol):
    def generate_structured(
        self, prompt: str, schema: type[ModelT]
    ) -> ModelT:
        ...


class GeminiClient:
    """Small adapter around the Gemini SDK used by the agent modules."""

    def __init__(self, api_key: str | None = None, model: str | None = None):
        key = api_key or GEMINI_API_KEY
        if not key:
            raise ValueError(
                "GEMINI_API_KEY is missing. Add it to .env before running the application."
            )

        try:
            from google import genai
            from google.genai import types
        except ImportError as error:
            raise RuntimeError(
                "google-genai is required for Gemini-backed runs. "
                "Install requirements.txt first."
            ) from error

        self._types = types
        self.client = genai.Client(api_key=key)
        self.model = model or GEMINI_MODEL

    def generate_text(self, prompt: str) -> str:
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=self._types.GenerateContentConfig(temperature=0.7),
        )
        return self._response_text(response)

    def generate_structured(
        self, prompt: str, schema: type[ModelT]
    ) -> ModelT:
        schema_json = schema.model_json_schema()
        config = self._types.GenerateContentConfig(
            temperature=0.3,
            response_mime_type="application/json",
            response_schema=schema_json,
        )

        first_response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config,
        )
        first_text = self._response_text(first_response)
        try:
            return schema.model_validate(json.loads(first_text))
        except (json.JSONDecodeError, ValidationError, TypeError) as error:
            repair_prompt = (
                "Repair the following model output. Return only valid JSON that "
                "matches this schema. Do not add commentary.\n\n"
                f"Schema:\n{json.dumps(schema_json, indent=2)}\n\n"
                f"Invalid output:\n{first_text}\n\n"
                f"Validation error:\n{error}"
            )
            repaired_response = self.client.models.generate_content(
                model=self.model,
                contents=repair_prompt,
                config=config,
            )
            repaired_text = self._response_text(repaired_response)
            try:
                return schema.model_validate(json.loads(repaired_text))
            except (json.JSONDecodeError, ValidationError, TypeError) as repair_error:
                raise RuntimeError(
                    "Gemini returned invalid structured output after one repair "
                    f"attempt: {repair_error}"
                ) from repair_error

    @staticmethod
    def _response_text(response: object) -> str:
        text = getattr(response, "text", None)
        if not text or not text.strip():
            raise RuntimeError("Gemini returned an empty response.")
        return text.strip()
