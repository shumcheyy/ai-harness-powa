"""
Unit tests for Pydantic models.

These tests do not require an API key.
"""

from harness.models import FileReview, Finding, ReviewReport


def test_finding_creation():
    finding = Finding(
        severity="high",
        category="sql-injection",
        description="Unsafe SQL query construction.",
        fix_suggestion="Use parameterized queries.",
        line_number=42,
    )
    assert finding.severity == "high"
    assert finding.line_number == 42


def test_review_report_counts():
    report = ReviewReport(
        target_dir="examples/vulnerable_app",
        file_reviews=[
            FileReview(
                file_path="examples/vulnerable_app/app.py",
                findings=[
                    Finding(
                        severity="critical",
                        category="hardcoded-secret",
                        description="Secret key is hardcoded.",
                        fix_suggestion="Load from environment.",
                    ),
                    Finding(
                        severity="medium",
                        category="missing-docstring",
                        description="No docstring.",
                        fix_suggestion="Add a docstring.",
                    ),
                ],
            ),
            FileReview(
                file_path="examples/vulnerable_app/auth.py",
                findings=[
                    Finding(
                        severity="high",
                        category="weak-cryptography",
                        description="MD5 used for password hashing.",
                        fix_suggestion="Use bcrypt or Argon2.",
                    ),
                ],
            ),
        ],
        summary="Test summary",
    )

    assert report.total_findings() == 3
    assert report.findings_by_severity() == {"critical": 1, "medium": 1, "high": 1}
