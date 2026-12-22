"""Core data models used by scanners, checks, and report renderers."""

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Literal


@dataclass(frozen=True, slots=True)
class CheckResult:
    check_id: str
    title: str
    status: Literal["pass", "warn", "fail", "skip"]
    weight: int
    points: int
    summary: str
    evidence: tuple[str, ...] = ()
    recommendation: str | None = None

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class RepositoryMetrics:
    files: int
    directories: int
    extensions: dict[str, int]
    total_bytes: int
    largest_files: tuple[tuple[str, int], ...] = ()

    def to_dict(self) -> dict[str, object]:
        return {
            "files": self.files,
            "directories": self.directories,
            "extensions": dict(sorted(self.extensions.items())),
            "total_bytes": self.total_bytes,
            "largest_files": [{"path": path, "bytes": size} for path, size in self.largest_files],
        }


@dataclass(frozen=True, slots=True)
class GitMetrics:
    is_git_repository: bool
    branch: str | None = None
    commit_count: int = 0
    latest_commit_date: str | None = None

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ScanReport:
    root: Path
    repository_name: str
    metrics: RepositoryMetrics
    git: GitMetrics
    checks: tuple[CheckResult, ...]
    score: int
    score_max: int
    generated_at: str
    tool_version: str = "0.1.0"
    warnings: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, object]:
        return {
            "schema_version": "1.0",
            "tool": {"name": "RepoPulse", "version": self.tool_version},
            "generated_at": self.generated_at,
            "repository": {
                "name": self.repository_name,
                "path": str(self.root),
                "git": self.git.to_dict(),
            },
            "metrics": self.metrics.to_dict(),
            "health": {
                "score": self.score,
                "maximum": self.score_max,
                "percentage": round(self.score / self.score_max * 100, 1) if self.score_max else 0,
            },
            "checks": [check.to_dict() for check in self.checks],
            "warnings": list(self.warnings),
        }
