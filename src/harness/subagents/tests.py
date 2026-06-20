"""
Test reviewer subagent.

This subagent evaluates the test coverage and quality for a given source file.
"""

from pathlib import Path

from harness.llm import LLMClient
from harness.models import FileReview
from harness.subagents.base import Subagent


class TestReviewer(Subagent):
    """Finds testing-related issues in source code."""

    name = "tests"

    def __init__(self, llm_client: LLMClient) -> None:
        super().__init__(llm_client)

    def get_system_prompt(self) -> str:
        return (
            "You are an expert test engineer. "
            "Analyze the provided Python file for testing-related issues.\n\n"
            "Focus on these categories:\n"
            "- missing-tests: no tests exist for critical functionality\n"
            "- weak-assertion: tests that do not actually verify behavior (e.g., assert True)\n"
            "- no-negative-tests: missing tests for error paths or invalid inputs\n"
            "- test-data-leak: tests using production data or secrets\n"
            "- flaky-test: tests dependent on timing, randomness, or external state\n"
            "- incomplete-coverage: obvious branches or edge cases not covered\n\n"
            "You may also look at files inside a tests/ directory if available, but your "
            "primary input is the source file. Consider what tests *should* exist for the "
            "logic in the file.\n\n"
            "For each issue, return:\n"
            "- severity: critical, high, medium, or low\n"
            "- category: one of the categories above or another precise label\n"
            "- description: what is missing or wrong and why it matters\n"
            "- fix_suggestion: concrete steps or example test code\n"
            "- line_number: approximate line number, if identifiable\n\n"
            "Return the result as a FileReview object with an empty findings list "
            "if no issues are found."
        )

    def _build_user_prompt(self, file_path: Path, source_code: str) -> str:
        return (
            f"Review the testing strategy for this Python file: {file_path}\n\n"
            f"```python\n{source_code}\n```\n\n"
            "Return a FileReview object containing your findings. "
            "If the file is itself a test file, evaluate the quality of the tests instead."
        )

    def review_file(self, file_path: Path, source_code: str) -> FileReview:
        return super().review_file(file_path, source_code)
