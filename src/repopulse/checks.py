"""Deterministic repository checks with explicit evidence and recommendations."""

from pathlib import Path

from repopulse.models import CheckResult, GitMetrics, RepositoryMetrics

DOC_FILES = ("README.md", "README.rst", "README.txt", "README")
LICENSE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING")


def run_checks(root: Path, git: GitMetrics, metrics: RepositoryMetrics) -> tuple[CheckResult, ...]:
    checks: list[CheckResult] = []
    readme = next((name for name in DOC_FILES if (root / name).is_file()), None)
    checks.append(CheckResult(
        "documentation.readme", "README present", "pass" if readme else "warn", 15,
        15 if readme else 7,
        "Project entry-point documentation was found." if readme else "No README file was found.",
        (readme,) if readme else (),
        None if readme else "Add a README explaining purpose, setup, and usage.",
    ))
    license_file = next((name for name in LICENSE_FILES if (root / name).is_file()), None)
    checks.append(CheckResult(
        "project.license", "License present", "pass" if license_file else "warn", 10,
        10 if license_file else 5,
        "A license file was found." if license_file else "No common license file was found.",
        (license_file,) if license_file else (),
        None if license_file else "Add a LICENSE file that states reuse conditions.",
    ))
    checks.append(CheckResult(
        "git.repository", "Git repository", "pass" if git.is_git_repository else "warn", 15,
        15 if git.is_git_repository else 8,
        "Git work tree detected." if git.is_git_repository else "Directory is not inside a Git work tree.",
        (f"branch: {git.branch or 'detached or unavailable'}",) if git.is_git_repository else (),
        None if git.is_git_repository else "Initialize Git if version history is expected.",
    ))
    workflows = root / ".github" / "workflows"
    workflow_files = sorted(workflows.glob("*.yml")) + sorted(workflows.glob("*.yaml")) if workflows.is_dir() else []
    checks.append(CheckResult(
        "automation.ci", "CI workflow", "pass" if workflow_files else "warn", 15,
        15 if workflow_files else 8,
        "GitHub Actions workflow files were found." if workflow_files else "No GitHub Actions workflow was found.",
        tuple(path.relative_to(root).as_posix() for path in workflow_files),
        None if workflow_files else "Consider adding automated checks to a CI workflow.",
    ))
    test_dirs = [name for name in ("tests", "test", "spec") if (root / name).is_dir()]
    test_files = list(root.glob("test_*.py")) + list(root.glob("*_test.go")) + list(root.glob("*.spec.*"))
    has_tests = bool(test_dirs or test_files)
    checks.append(CheckResult(
        "quality.tests", "Test structure", "pass" if has_tests else "warn", 20,
        20 if has_tests else 10,
        "A conventional test directory or test file was found." if has_tests else "No conventional test directory or test file was detected.",
        tuple(test_dirs + [path.name for path in test_files[:10]]),
        None if has_tests else "Add automated tests; detection is heuristic and may miss custom layouts.",
    ))
    large = tuple(f"{path} ({size} bytes)" for path, size in metrics.largest_files)
    checks.append(CheckResult(
        "maintenance.large_files", "Large files", "warn" if large else "pass", 10,
        5 if large else 10,
        f"{len(large)} file(s) at or above the configured 1 GiB threshold." if large else "No files at or above the configured 1 GiB threshold.",
        large,
        "Review whether large generated or binary files belong in version control." if large else None,
    ))
    return tuple(checks)
