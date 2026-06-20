"""
Unit tests for the LLM client.

These tests use a fake OpenAI client so they do not require an API key.
"""

from unittest.mock import MagicMock

from harness.llm import LLMClient
from harness.models import FileReview, Finding


class FakeChoice:
    def __init__(self, content: str):
        self.message = MagicMock()
        self.message.content = content


class FakeCompletions:
    def __init__(self, response_content: str):
        self._response_content = response_content

    def create(self, **kwargs):
        response = MagicMock()
        response.choices = [FakeChoice(self._response_content)]
        return response


class FakeOpenAI:
    def __init__(self, response_content: str):
        self.chat = MagicMock()
        self.chat.completions = FakeCompletions(response_content)


def test_complete_structured_parses_json():
    """The LLM client should parse JSON responses into Pydantic models."""
    fake_response = FileReview(
        file_path="test.py",
        findings=[
            Finding(
                severity="high",
                category="hardcoded-secret",
                description="Found a hardcoded secret.",
                fix_suggestion="Use environment variables.",
                line_number=5,
            ),
        ],
    ).model_dump_json()

    client = LLMClient(api_key="fake", base_url="https://fake", model="fake-model")
    client.client = FakeOpenAI(fake_response)

    result = client.complete_structured(
        system_prompt="You are a reviewer.",
        user_content="Review this file.",
        response_model=FileReview,
    )

    assert result.file_path == "test.py"
    assert len(result.findings) == 1
    assert result.findings[0].severity == "high"


def test_complete_structured_strips_markdown_fences():
    """The LLM client should handle JSON wrapped in markdown fences."""
    fake_response = FileReview(
        file_path="test.py",
        findings=[],
    ).model_dump_json()
    fenced = f"```json\n{fake_response}\n```"

    client = LLMClient(api_key="fake", base_url="https://fake", model="fake-model")
    client.client = FakeOpenAI(fenced)

    result = client.complete_structured(
        system_prompt="You are a reviewer.",
        user_content="Review this file.",
        response_model=FileReview,
    )

    assert result.file_path == "test.py"
    assert result.findings == []
