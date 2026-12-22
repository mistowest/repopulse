"""Filesystem inventory with conservative defaults and safe symlink handling."""

from collections import Counter
from pathlib import Path

from repopulse.models import RepositoryMetrics

DEFAULT_IGNORES = {
    ".git", ".hg", ".svn", ".venv", "venv", "__pycache__", ".mypy_cache",
    ".pytest_cache", ".ruff_cache", "node_modules", "vendor", "dist", "build",
    ".tox", ".nox", ".idea", ".vscode",
}


def scan_filesystem(
    root: Path,
    *,
    ignore: set[str] | None = None,
    max_file_size: int = 1024 * 1024 * 1024,
    largest_limit: int = 10,
) -> RepositoryMetrics:
    """Inventory regular files without following symlinks or entering common build dirs."""
    ignored = DEFAULT_IGNORES | (ignore or set())
    extensions: Counter[str] = Counter()
    largest: list[tuple[str, int]] = []
    files = directories = total_bytes = 0

    for path in sorted(root.rglob("*")):
        try:
            relative = path.relative_to(root)
            if any(part in ignored for part in relative.parts) or path.is_symlink():
                continue
            if path.is_dir():
                directories += 1
                continue
            if not path.is_file():
                continue
            size = path.stat().st_size
        except OSError:
            continue
        files += 1
        total_bytes += size
        extensions[path.suffix.lower() or "[no extension]"] += 1
        if size >= max_file_size:
            largest.append((relative.as_posix(), size))

    largest.sort(key=lambda item: item[1], reverse=True)
    return RepositoryMetrics(files, directories, dict(extensions), total_bytes, tuple(largest[:largest_limit]))
