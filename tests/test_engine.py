from pathlib import Path

from repopulse.engine import scan_repository


def test_scan_returns_consistent_explainable_score(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Demo", encoding="utf-8")
    report = scan_repository(tmp_path)
    assert report.repository_name == tmp_path.name
    assert report.score_max == sum(check.weight for check in report.checks)
    assert report.score == sum(check.points for check in report.checks)
    assert all(check.points <= check.weight for check in report.checks)
