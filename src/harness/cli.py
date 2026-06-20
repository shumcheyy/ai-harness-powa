"""
Command-line interface for the harness.

We use Typer because it gives us a nice CLI with minimal boilerplate
and automatic --help text.
"""

from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel

from harness import __version__
from harness.harness import ReviewHarness

app = typer.Typer(
    name="harness",
    help="AI-powered code review harness with subagents.",
    no_args_is_help=True,
)
console = Console()


@app.command()
def review(
    target_dir: Path = typer.Argument(
        ...,
        exists=True,
        file_okay=False,
        dir_okay=True,
        readable=True,
        help="Directory containing the code to review.",
    ),
    output_dir: Path = typer.Option(
        default=Path("reports"),
        help="Directory where report.md and report.json will be written.",
    ),
    dry_run: bool = typer.Option(
        default=False,
        help="List files that would be reviewed without calling the LLM.",
    ),
) -> None:
    """Review a directory and generate Markdown + JSON reports."""
    if dry_run:
        files = ReviewHarness.discover_files(target_dir)
        console.print(Panel(f"Would review {len(files)} files:", title="Dry run"))
        for f in files:
            console.print(f"  - {f}")
        raise typer.Exit()

    harness = ReviewHarness()
    console.print(f"[bold blue]Reviewing[/bold blue] {target_dir} ...")
    report = harness.review_directory(target_dir)
    harness.write_reports(report, output_dir)

    console.print(
        Panel(
            f"Review complete.\n"
            f"Total findings: {report.total_findings()}\n"
            f"Reports written to:\n"
            f"  - {output_dir / 'report.md'}\n"
            f"  - {output_dir / 'report.json'}",
            title="Success",
            style="green",
        )
    )


@app.command()
def version() -> None:
    """Show the harness version."""
    console.print(f"harness version {__version__}")


if __name__ == "__main__":
    app()
