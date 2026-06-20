"""
Base class for all subagents.

A subagent is a small, specialized agent with:
- A focused system prompt
- A single responsibility (security, style, tests, etc.)
- A consistent interface the harness can call
"""

from abc import ABC, abstractmethod
from pathlib import Path

from harness.llm import LLMClient
from harness.models import FileReview


class Subagent(ABC):
    """Abstract base class for review subagents."""

    name: str = "subagent"

    def __init__(self, llm_client: LLMClient) -> None:
        self.llm = llm_client

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt that defines this subagent's role."""
        raise NotImplementedError

    def review_file(self, file_path: Path, source_code: str) -> FileReview:
        """
        Review a single file and return structured findings.

        The default implementation builds a user prompt from the file contents
        and asks the LLM to return a FileReview object.
        """
        user_prompt = self._build_user_prompt(file_path, source_code)
        return self.llm.complete_structured(
            system_prompt=self.get_system_prompt(),
            user_content=user_prompt,
            response_model=FileReview,
        )

    def _build_user_prompt(self, file_path: Path, source_code: str) -> str:
        """Create the user prompt sent to the LLM for a file review."""
        return (
            f"Review the following Python file: {file_path}\n\n"
            f"```python\n{source_code}\n```\n\n"
            "Return your findings as structured JSON matching the FileReview schema. "
            "If there are no issues, return an empty findings list."
        )
