"""
Security reviewer subagent.

This subagent focuses on cybersecurity issues in Python code.
It uses both LLM reasoning and knowledge of common vulnerability classes.
"""

from pathlib import Path

from harness.llm import LLMClient
from harness.models import FileReview
from harness.subagents.base import Subagent


class SecurityReviewer(Subagent):
    """Finds security vulnerabilities in source code."""

    name = "security"

    def __init__(self, llm_client: LLMClient) -> None:
        super().__init__(llm_client)

    def get_system_prompt(self) -> str:
        return (
            "You are an expert security code reviewer. "
            "Analyze the provided Python file for security vulnerabilities.\n\n"
            "Focus on these categories:\n"
            "- hardcoded-secret: API keys, passwords, tokens, or secrets embedded in code\n"
            "- sql-injection: unsafe string concatenation or formatting in SQL queries\n"
            "- command-injection: unsafe use of os.system, subprocess, eval, exec\n"
            "- weak-cryptography: broken or weak hash algorithms like MD5, SHA1, or custom crypto\n"
            "- missing-authentication: endpoints or functions lacking auth checks\n"
            "- missing-authorization: missing permission checks\n"
            "- remote-code-execution: eval, exec, pickle.loads, yaml.unsafe_load, etc.\n"
            "- information-disclosure: debug endpoints, verbose errors, exposed internal state\n"
            "- insecure-deserialization: pickle, yaml.load without Loader, etc.\n\n"
            "For each issue, return:\n"
            "- severity: critical, high, medium, or low\n"
            "- category: one of the categories above or another precise label\n"
            "- description: what the issue is and why it is dangerous\n"
            "- fix_suggestion: concrete steps or code snippet to fix it\n"
            "- line_number: approximate line number, if identifiable\n\n"
            "Return the result as a FileReview object with an empty findings list "
            "if no issues are found."
        )

    def _build_user_prompt(self, file_path: Path, source_code: str) -> str:
        return (
            f"Perform a security review of this Python file: {file_path}\n\n"
            f"```python\n{source_code}\n```\n\n"
            "Return a FileReview object containing your findings."
        )

    def review_file(self, file_path: Path, source_code: str) -> FileReview:
        return super().review_file(file_path, source_code)
