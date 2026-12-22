"""Command-line interface."""

from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from repopulse import __version__
from repopulse.engine import scan_repository
from repopulse.report import write_json, write_markdown

app = typer.Typer(
    name="repopulse",
    help="Inspect Git repositories and generate evidence-based health reports.",
    no_args_is_help=True,
    add_completion=False,
)
console = Console()


@app.command()
def scan(
    path: Annotated[Path, typer.Argument(help="Repository directory to inspect.")] = Path("."),
    json_output: Annotated[Path, typer.Option("--json", help="JSON report destination.")] = Path("repopulse-report.json"),
    markdown_output: Annotated[Path, typer.Option("--markdown", help="Markdown report destination.")] = Path("repopulse-report.md"),
    no_reports: Annotated[bool, typer.Option("--no-reports", help="Print results without writing report files.")] = False,
) -> None:
    """Scan a local directory and report repository health."""
    try:
        report = scan_repository(path)
    except (OSError, RuntimeError) as error:
        console.print(f"[red]Scan failed:[/red] {error}")
        raise typer.Exit(code=2) from error
    percentage = round(report.score / report.score_max * 100, 1) if report.score_max else 0
    console.print(f"\n[bold]RepoPulse[/bold] v{__version__}")
    console.print(f"Repository: [cyan]{report.repository_name}[/cyan]")
    console.print(f"Path: {report.root}")
    console.print(f"Health: [bold]{report.score}/{report.score_max} ({percentage}%)[/bold]\n")
    table = Table("Status", "Check", "Points", "Finding")
    for check in report.checks:
        color = {"pass": "green", "warn": "yellow", "fail": "red", "skip": "dim"}[check.status]
        table.add_row(f"[{color}]{check.status.upper()}[/{color}]", check.title, f"{check.points}/{check.weight}", check.summary)
    console.print(table)
    console.print(f"\nFiles: {report.metrics.files} | Directories: {report.metrics.directories} | Commits: {report.git.commit_count}")
    if not no_reports:
        write_json(report, json_output)
        write_markdown(report, markdown_output)
        console.print(f"\nReports written: {json_output} and {markdown_output}")


if __name__ == "__main__":
    app()
