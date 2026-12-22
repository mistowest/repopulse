from pathlib import Path

from repopulse.scanner import scan_filesystem


def test_scanner_counts_files_and_ignores_git(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / ".git").mkdir()
    (tmp_path / "src" / "main.py").write_text("print('hello')", encoding="utf-8")
    (tmp_path / ".git" / "config").write_text("ignored", encoding="utf-8")
    metrics = scan_filesystem(tmp_path)
    assert metrics.files == 1
    assert metrics.directories == 1
    assert metrics.extensions == {".py": 1}


def test_scanner_handles_extensionless_files(tmp_path: Path) -> None:
    (tmp_path / "README").write_text("hello", encoding="utf-8")
    metrics = scan_filesystem(tmp_path)
    assert metrics.files == 1
    assert metrics.extensions == {"[no extension]": 1}


def test_scanner_does_not_follow_symlinks(tmp_path: Path) -> None:
    target = tmp_path / "target.txt"
    target.write_text("content", encoding="utf-8")
    link = tmp_path / "link.txt"
    try:
        link.symlink_to(target)
    except OSError:
        return
    assert scan_filesystem(tmp_path).files == 1
