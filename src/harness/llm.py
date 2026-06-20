"""
LLM client wrapper for OpenCode Go.

OpenCode Go exposes an OpenAI-compatible chat completions endpoint, so we can use
the official `openai` Python SDK and just point it at the OpenCode Go base URL.
"""

import os
from typing import TypeVar

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

# Load environment variables from .env file in the project root.
# This keeps API keys out of source control.
load_dotenv()

T = TypeVar("T", bound=BaseModel)


class LLMClient:
    """Thin wrapper around OpenAI SDK for OpenCode Go."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
    ) -> None:
        # Use provided values or fall back to environment variables.
        # This makes the client easy to test and configure.
        self.api_key = api_key or os.getenv("OPENCODE_GO_API_KEY")
        self.base_url = base_url or os.getenv(
            "OPENCODE_GO_BASE_URL", "https://opencode.ai/zen/go/v1"
        )
        self.model = model or os.getenv("DEFAULT_MODEL", "kimi-k2.7-code")

        if not self.api_key:
            raise ValueError(
                "OpenCode Go API key is required. "
                "Set OPENCODE_GO_API_KEY in your environment or .env file."
            )

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
        )

    def complete_structured(
        self,
        system_prompt: str,
        user_content: str,
        response_model: type[T],
        temperature: float = 0.2,
    ) -> T:
        """
        Send a chat completion request and parse the response into a Pydantic model.

        We ask the model to return JSON, then parse and validate it against the
        provided Pydantic model. This approach works with most OpenAI-compatible
        endpoints, including OpenCode Go.
        """
        # Append a clear instruction to return JSON.
        json_instruction = (
            "\n\nYou must respond with a single valid JSON object. "
            "Do not include markdown code fences, explanations, or any text outside the JSON."
        )

        messages = [
            {"role": "system", "content": system_prompt + json_instruction},
            {"role": "user", "content": user_content},
        ]

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            response_format={"type": "json_object"},
            temperature=temperature,
        )

        content = response.choices[0].message.content
        if not content:
            raise RuntimeError("LLM returned empty response.")

        # Strip any accidental markdown fences just in case.
        content = content.strip()
        if content.startswith("```"):
            content = (
                content.removeprefix("```json")
                .removeprefix("```")
                .removesuffix("```")
                .strip()
            )

        return response_model.model_validate_json(content)

    def complete_text(self, system_prompt: str, user_content: str, temperature: float = 0.2) -> str:
        """Send a chat completion request and return raw text."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            temperature=temperature,
        )
        return response.choices[0].message.content or ""
