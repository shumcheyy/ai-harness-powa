"""
Style and code-quality reviewer subagent.

This subagent focuses on maintainability, readability, and Python conventions.
"""

from pathlib import Path

from harness.llm import LLMClient
from harness.models import FileReview
from harness.subagents.base import Subagent


class StyleReviewer(Subagent):
    """Finds code-quality and style issues in source code."""

    name = "style"

    def __init__(self, llm_client: LLMClient) -> None:
        super().__init__(llm_client)

    def get_system_prompt(self) -> str:
        return (
            "You are an expert Python code-quality reviewer. "
            "Analyze the provided Python file for maintainability and style issues.\n\n"
            "Focus on these categories:\n"
            "- long-function: functions or methods that are too long or do too much\n"
            "- poor-naming: unclear variable, function, or class names\n"
            "- missing-docstring: public functions/classes without docstrings\n"
            "- duplicated-logic: repeated code that could be refactored\n"
            "- broad-except: catching overly broad exceptions\n"
            "- bare-except: bare except clauses\n"
            "- unused-import: imports that are not used\n"
            "- complex-nesting: deeply nested conditionals or loops\n"
            "- magic-number: unexplained numeric literals\n"
            "- type-safety: missing type hints or unclear types\n\n"
            "For each issue, return:\n"
            "- severity: critical, high, medium, or low\n"
            "- category: one of the categories above or another precise label\n"
            "- description: what the issue is and why it hurts maintainability\n"
            "- fix_suggestion: concrete steps or code snippet to improve it\n"
            "- line_number: approximate line number, if identifiable\n\n"
            "Return the result as a FileReview object with an empty findings list "
            "if no issues are found."
        )

    def _build_user_prompt(self, file_path: Path, source_code: str) -> str:
        return (
            f"Perform a code-quality review of this Python file: {file_path}\n\n"
            f"```python\n{source_code}\n```\n\n"
            "Return a FileReview object containing your findings."
        )

    def review_file(self, file_path: Path, source_code: str) -> FileReview:
        return super().review_file(file_path, source_code)
