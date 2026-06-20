"""
Pydantic v2 models for structured subagent output.

Using Pydantic gives us:
- Type safety
- Automatic JSON parsing
- Validation of LLM responses
- Clear schema for each subagent to follow
"""

from pydantic import BaseModel, Field


class Finding(BaseModel):
    """A single issue found by a subagent."""

    severity: str = Field(
        ...,
        description="Severity of the issue: critical, high, medium, or low.",
    )
    category: str = Field(
        ...,
        description=(
            "Category of the issue, e.g., sql-injection, hardcoded-secret, style, missing-test."
        ),
    )
    description: str = Field(
        ...,
        description="Clear explanation of what the issue is and why it matters.",
    )
    fix_suggestion: str = Field(
        ...,
        description="Concrete suggestion for how to fix or mitigate the issue.",
    )
    line_number: int | None = Field(
        None,
        description="Approximate line number where the issue occurs, if known.",
    )


class FileReview(BaseModel):
    """All findings for a single file."""

    file_path: str = Field(..., description="Path to the reviewed file.")
    findings: list[Finding] = Field(
        default_factory=list,
        description="List of findings for this file.",
    )


class ReviewReport(BaseModel):
    """The final combined report produced by the harness."""

    target_dir: str = Field(..., description="Directory that was reviewed.")
    file_reviews: list[FileReview] = Field(
        default_factory=list,
        description="Findings grouped by file.",
    )
    summary: str = Field(
        ...,
        description="High-level summary of the review results.",
    )

    def total_findings(self) -> int:
        """Return the total number of findings across all files."""
        return sum(len(fr.findings) for fr in self.file_reviews)

    def findings_by_severity(self) -> dict:
        """Return a count of findings grouped by severity."""
        counts = {}
        for fr in self.file_reviews:
            for finding in fr.findings:
                counts[finding.severity] = counts.get(finding.severity, 0) + 1
        return counts
