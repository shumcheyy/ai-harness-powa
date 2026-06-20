"""
Main harness / orchestrator.

The harness is the central controller. It does not do the actual reviewing itself.
Instead, it:
1. Discovers files in the target directory.
2. Loads specialized subagents.
3. Dispatches each file to each subagent.
4. Collects structured results.
5. Generates a combined Markdown + JSON report.
"""

import os
from pathlib import Path

from harness.llm import LLMClient
from harness.models import FileReview, Finding, ReviewReport
from harness.subagents.base import Subagent
from harness.subagents.security import SecurityReviewer
from harness.subagents.style import StyleReviewer
from harness.subagents.tests import TestReviewer


class ReviewHarness:
    """Coordinates subagents to review a codebase."""

    def __init__(
        self,
        llm_client: LLMClient | None = None,
        subagents: list[Subagent] | None = None,
    ) -> None:
        # If no client is provided, create one from environment variables.
        self.llm = llm_client or LLMClient()

        # If no subagents are provided, use the default set.
        # This makes the harness easy to extend: pass your own subagents.
        self.subagents = subagents or [
            SecurityReviewer(self.llm),
            StyleReviewer(self.llm),
            TestReviewer(self.llm),
        ]

    @staticmethod
    def discover_files(target_dir: Path, extensions: tuple = (".py",)) -> list[Path]:
        """
        Find all files with the given extensions under target_dir.

        We skip hidden directories, __pycache__, and virtual environments.
        """
        files: list[Path] = []
        skip_dirs = {"__pycache__", ".git", ".venv", "venv", ".pytest_cache", "node_modules"}

        for root, dirs, filenames in os.walk(target_dir):
            # Modify dirs in place to avoid descending into skipped directories.
            dirs[:] = [d for d in dirs if d not in skip_dirs and not d.startswith(".")]
            for filename in filenames:
                if filename.endswith(extensions):
                    files.append(Path(root) / filename)

        # Sort for deterministic output.
        return sorted(files)

    def review_directory(self, target_dir: Path) -> ReviewReport:
        """
        Review all discovered files and return a combined report.

        For now, each subagent reviews each file independently.
        Future steps will add shared state so subagents can see each other's results.
        """
        self.target_dir = target_dir
        files = self.discover_files(target_dir)
        file_reviews: list[FileReview] = []

        for file_path in files:
            # Read the source code once and pass it to each subagent.
            # This is a lightweight form of "tool use": the harness provides
            # the file contents to the agent.
            try:
                source_code = file_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                # Skip binary or non-text files.
                continue

            all_findings_for_file: list[Finding] = []
            for subagent in self.subagents:
                review = subagent.review_file(file_path, source_code)
                # Ensure the file path in the review matches the actual file.
                review.file_path = str(file_path)
                all_findings_for_file.extend(review.findings)

            file_reviews.append(
                FileReview(
                    file_path=str(file_path),
                    findings=all_findings_for_file,
                )
            )

        summary = self._generate_summary(file_reviews)
        return ReviewReport(
            target_dir=str(target_dir),
            file_reviews=file_reviews,
            summary=summary,
        )

    def _generate_summary(self, file_reviews: list[FileReview]) -> str:
        """Create a plain-text summary of the review."""
        total = sum(len(fr.findings) for fr in file_reviews)
        severity_counts = {}
        for fr in file_reviews:
            for finding in fr.findings:
                severity_counts[finding.severity] = severity_counts.get(finding.severity, 0) + 1

        lines = [
            f"Reviewed directory: {self.target_dir if hasattr(self, 'target_dir') else 'unknown'}",
            f"Files reviewed: {len(file_reviews)}",
            f"Total findings: {total}",
        ]
        if severity_counts:
            lines.append("Findings by severity:")
            for severity in ["critical", "high", "medium", "low"]:
                if severity in severity_counts:
                    lines.append(f"  - {severity}: {severity_counts[severity]}")
        else:
            lines.append("No issues found.")

        return "\n".join(lines)

    def write_reports(self, report: ReviewReport, output_dir: Path) -> None:
        """Write the Markdown and JSON reports to disk."""
        output_dir.mkdir(parents=True, exist_ok=True)

        json_path = output_dir / "report.json"
        json_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")

        md_path = output_dir / "report.md"
        md_path.write_text(self._render_markdown(report), encoding="utf-8")

    def _render_markdown(self, report: ReviewReport) -> str:
        """Convert a ReviewReport to a human-readable Markdown string."""
        lines = [
            "# Code Review Report",
            "",
            f"**Target directory:** `{report.target_dir}`",
            f"**Total findings:** {report.total_findings()}",
            "",
            "## Summary",
            "",
            report.summary,
            "",
            "## Findings by file",
            "",
        ]

        for file_review in report.file_reviews:
            lines.append(f"### `{file_review.file_path}`")
            lines.append("")
            if not file_review.findings:
                lines.append("No issues found.")
                lines.append("")
                continue

            for finding in file_review.findings:
                line_info = f" (line {finding.line_number})" if finding.line_number else ""
                lines.append(
                    f"- **[{finding.severity.upper()}]** {finding.category}{line_info}: "
                    f"{finding.description}"
                )
                lines.append(f"  - *Fix:* {finding.fix_suggestion}")
                lines.append("")

        return "\n".join(lines)
