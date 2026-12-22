"""Stable JSON and human-readable Markdown report renderers."""

import json
from pathlib import Path

from repopulse.models import ScanReport


def write_json(report: ScanReport, destination: Path) -> None:
    destination.write_text(json.dumps(report.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def render_markdown(report: ScanReport) -> str:
    percentage = round(report.score / report.score_max * 100, 1) if report.score_max else 0
    lines = [
        f"# RepoPulse report: {report.repository_name}", "",
        f"- Generated: {report.generated_at}",
        f"- Path: {report.root}",
        f"- Health: **{report.score}/{report.score_max} ({percentage}%)**",
        f"- Git: **{'detected' if report.git.is_git_repository else 'not detected'}**", "",
        "## Repository metrics", "",
        f"- Files: {report.metrics.files}",
        f"- Directories: {report.metrics.directories}",
        f"- Total size: {report.metrics.total_bytes} bytes",
        f"- Commits: {report.git.commit_count}", "",
        "## Checks", "",
        "| Status | Check | Points | Finding |",
        "|---|---|---:|---|",
    ]
    for check in report.checks:
        finding = check.summary.replace("|", "\\|")
        lines.append(f"| {check.status.upper()} | {check.title} | {check.points}/{check.weight} | {finding} |")
        lines.extend(f"  - Evidence: {item}" for item in check.evidence)
        if check.recommendation:
            lines.append(f"  - Recommendation: {check.recommendation}")
    lines.extend(["", "## Extension inventory", ""])
    if report.metrics.extensions:
        lines.extend(f"- {ext}: {count}" for ext, count in sorted(report.metrics.extensions.items(), key=lambda item: (-item[1], item[0])))
    else:
        lines.append("- No files found.")
    return "\n".join(lines) + "\n"


def write_markdown(report: ScanReport, destination: Path) -> None:
    destination.write_text(render_markdown(report), encoding="utf-8")
