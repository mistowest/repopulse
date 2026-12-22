import subprocess
from pathlib import Path

from repopulse.git import scan_git


def test_non_git_directory_is_reported(tmp_path: Path) -> None:
    result = scan_git(tmp_path)
    assert result.is_git_repository is False
    assert result.commit_count == 0


def test_git_repository_metadata(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.email", "test@example.com"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.name", "Test"], check=True)
    (tmp_path / "README.md").write_text("test", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "README.md"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "initial"], check=True)
    result = scan_git(tmp_path)
    assert result.is_git_repository is True
    assert result.commit_count == 1
    assert result.latest_commit_date is not None
