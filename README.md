# RepoPulse

**Know the health of your repository.**

RepoPulse is a local-first command-line tool for inspecting Git repositories and producing transparent, evidence-based maintenance reports.

## Current capabilities

- Inventory files, directories, extensions, and total size.
- Collect read-only Git metadata: current branch, commit count, and latest commit date.
- Check for a README, license, GitHub Actions workflows, and conventional test locations.
- Flag individual files at or above the configurable scanner threshold (1 GiB by default).
- Calculate an explainable score from explicit check weights and earned points.
- Export structured JSON and readable Markdown reports.

The initial checks are intentionally conservative. A missing convention is a warning, not a claim that the source code is defective. Test discovery is heuristic and can miss custom layouts.

## Requirements

- Python 3.12+
- Git (optional; Git metadata is skipped when unavailable)

## Installation

    python -m pip install .

For development:

    git clone https://github.com/mistowest/repopulse.git
    cd repopulse
    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e ".[dev]"

## Usage

Scan the current directory:

    repopulse scan

Scan another repository:

    repopulse scan /path/to/repository

Choose report destinations:

    repopulse scan . --json out/health.json --markdown out/health.md

Print results without creating files:

    repopulse scan . --no-reports

The default output files are repopulse-report.json and repopulse-report.md in the current working directory.

## Design principles

- **Local-first:** scanning does not require network access.
- **Read-only:** RepoPulse does not modify the inspected repository.
- **Evidence-based:** every check includes its status, score contribution, and supporting evidence.
- **Transparent scoring:** the report exposes each check's weight and earned points.
- **Conservative interpretation:** heuristics are disclosed and should not be mistaken for semantic code analysis.

## Development checks

    ruff check .
    mypy src
    pytest --cov=repopulse --cov-report=term-missing

## Project status

RepoPulse is in early development. The current implementation is an initial foundation; dependency analysis, richer language-aware test discovery, configurable policies, and additional report formats are planned.

## License

MIT. See [LICENSE](LICENSE).
