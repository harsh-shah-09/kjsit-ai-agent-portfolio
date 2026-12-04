import logging
import os
import time
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

from shared.pii_scrubber import scrub_pii

load_dotenv()

logger = logging.getLogger(__name__)


class GeminiClient:
    """Reusable Gemini API client with retry logic and PII protection."""

    def __init__(self, model: str = "gemini-3.5-flash-lite", max_retries: int = 5):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY not found. Set it in your .env file or environment."
            )
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.max_retries = max_retries

    def generate(
        self,
        prompt: str,
        system_instruction: str | None = None,
        response_schema: type[BaseModel] | None = None,
        temperature: float = 0.2,
        scrub_input: bool = True,
    ) -> Any:
        """
        Generates content from Gemini with automatic retries and optional Pydantic schema.
        """
        safe_prompt = prompt
        if scrub_input:
            safe_prompt, count = scrub_pii(prompt)
            if count > 0:
                logger.info("Scrubbed %d PII entities before sending to LLM.", count)

        config_kwargs: dict[str, Any] = {"temperature": temperature}
        if system_instruction:
            config_kwargs["system_instruction"] = system_instruction
        if response_schema:
            config_kwargs["response_mime_type"] = "application/json"
            config_kwargs["response_schema"] = response_schema

        config = types.GenerateContentConfig(**config_kwargs)

        for attempt in range(1, self.max_retries + 1):
            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=safe_prompt,
                    config=config,
                )
                if response_schema:
                    return response_schema.model_validate_json(response.text)
                return response.text
            except Exception as exc:
                if attempt == self.max_retries:
                    logger.error("Gemini API failed after %d attempts: %s", attempt, exc)
                    raise
                err_str = str(exc)
                sleep_seconds = 60 if "429" in err_str else 3 * attempt
                logger.warning(
                    "Attempt %d failed (%s). Retrying in %ds...",
                    attempt,
                    exc,
                    sleep_seconds,
                )
                time.sleep(sleep_seconds)