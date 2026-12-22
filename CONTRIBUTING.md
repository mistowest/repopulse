# Contributing

Contributions are welcome. Please open an issue before large changes so the scope can be discussed.

## Development setup

Requires Python 3.12+ and Git.

    git clone https://github.com/mistowest/repopulse.git
    cd repopulse
    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e ".[dev]"

## Quality checks

    ruff check .
    mypy src
    pytest

## Guidelines

- Keep scans read-only and local by default.
- Every check must provide a clear explanation and supporting evidence.
- Avoid treating absent conventions as proof of poor code quality.
- Add tests for new checks and edge cases.
- Do not add network access to the default scan path.
