"""Git metadata collection using bounded, read-only subprocess calls."""

import subprocess
from pathlib import Path

from repopulse.models import GitMetrics


def _git(root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def scan_git(root: Path) -> GitMetrics:
    """Return basic Git metadata; never modifies the repository."""
    if _git(root, "rev-parse", "--is-inside-work-tree") != "true":
        return GitMetrics(is_git_repository=False)
    branch = _git(root, "branch", "--show-current") or None
    count_text = _git(root, "rev-list", "--count", "HEAD")
    try:
        count = int(count_text) if count_text is not None else 0
    except ValueError:
        count = 0
    return GitMetrics(
        is_git_repository=True,
        branch=branch,
        commit_count=count,
        latest_commit_date=_git(root, "log", "-1", "--format=%cI") or None,
    )
