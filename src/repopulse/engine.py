"""Orchestration layer for a complete repository scan."""

from datetime import UTC, datetime
from pathlib import Path

from repopulse import __version__
from repopulse.checks import run_checks
from repopulse.git import scan_git
from repopulse.models import ScanReport
from repopulse.scanner import scan_filesystem
from repopulse.scoring import calculate_score


def scan_repository(root: Path) -> ScanReport:
    resolved = root.expanduser().resolve(strict=True)
    if not resolved.is_dir():
        raise NotADirectoryError(f"Not a directory: {resolved}")
    metrics = scan_filesystem(resolved)
    git = scan_git(resolved)
    checks = run_checks(resolved, git, metrics)
    score, maximum = calculate_score(checks)
    return ScanReport(
        root=resolved,
        repository_name=resolved.name or str(resolved),
        metrics=metrics,
        git=git,
        checks=checks,
        score=score,
        score_max=maximum,
        generated_at=datetime.now(UTC).isoformat(),
        tool_version=__version__,
    )
