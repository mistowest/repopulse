"""Explainable scoring: points are earned directly by individual checks."""

from repopulse.models import CheckResult


def calculate_score(checks: tuple[CheckResult, ...]) -> tuple[int, int]:
    """Return earned and possible points without hidden multipliers."""
    return sum(check.points for check in checks), sum(check.weight for check in checks)
