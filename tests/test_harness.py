"""
Unit tests for the harness orchestrator.

These tests use a fake LLM client so they do not require an API key or network access.
"""

from pathlib import Path

from harness.harness import ReviewHarness
from harness.llm import LLMClient
from harness.models import FileReview, Finding


class FakeLLMClient(LLMClient):
    """A fake LLM client that returns predefined findings."""

    def __init__(self, findings=None):
        # Skip the real __init__ so we don't need an API key.
        self.api_key = "fake"
        self.base_url = "https://fake"
        self.model = "fake-model"
        self.client = None
        self._findings = findings or []

    def complete_structured(self, system_prompt, user_content, response_model, temperature=0.2):
        # Always return a FileReview with the configured findings.
        return FileReview(file_path="fake.py", findings=self._findings)

    def complete_text(self, system_prompt, user_content, temperature=0.2):
        return "fake summary"


def test_discover_files(tmp_path: Path):
    """The harness should discover Python files and skip __pycache__."""
    (tmp_path / "main.py").write_text("x = 1")
    (tmp_path / "__pycache__").mkdir()
    (tmp_path / "__pycache__" / "cached.cpython-312.pyc").write_text("cached")
    (tmp_path / "README.md").write_text("# readme")

    harness = ReviewHarness(llm_client=FakeLLMClient())
    files = harness.discover_files(tmp_path)

    assert len(files) == 1
    assert files[0].name == "main.py"


def test_review_directory_with_mock(tmp_path: Path):
    """The harness should aggregate findings from subagents."""
    (tmp_path / "app.py").write_text("password = 'secret'")

    fake_finding = Finding(
        severity="critical",
        category="hardcoded-secret",
        description="Hardcoded password.",
        fix_suggestion="Use environment variables.",
        line_number=1,
    )
    harness = ReviewHarness(llm_client=FakeLLMClient(findings=[fake_finding]))
    report = harness.review_directory(tmp_path)

    assert report.target_dir == str(tmp_path)
    assert report.total_findings() == 3  # one finding per subagent, 3 subagents
    assert any(f.category == "hardcoded-secret" for fr in report.file_reviews for f in fr.findings)


def test_write_reports(tmp_path: Path):
    """The harness should write Markdown and JSON reports."""
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("x = 1")

    harness = ReviewHarness(llm_client=FakeLLMClient())
    report = harness.review_directory(tmp_path / "src")

    output_dir = tmp_path / "reports"
    harness.write_reports(report, output_dir)

    assert (output_dir / "report.md").exists()
    assert (output_dir / "report.json").exists()

    md_content = (output_dir / "report.md").read_text()
    assert "Code Review Report" in md_content
