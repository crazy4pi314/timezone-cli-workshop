# timezone-cli Workshop Project

## Build & Run

```bash
uv sync                              # install dependencies
uv run timezone-cli --help           # run the CLI
uv run pytest -v                     # run all tests
uv run pytest tests/test_cli.py::TestDiffCommand::test_diff_same_timezone -v  # run single test
```

## Architecture

- **`src/timezone_cli/cli.py`** — single-file CLI using click for commands + rich for table output
- **`tests/test_cli.py`** — pytest tests using click's `CliRunner` for invocation
- Four commands: `now`, `convert`, `list`, `diff` — all doing timezone operations via `pytz`

## Key Conventions

- CLI entry point registered in `pyproject.toml` as `timezone-cli = "timezone_cli.cli:cli"`
- All timezone operations use `pytz` (not stdlib `zoneinfo`) — this is intentional for the workshop
- Tests are grouped by command in test classes (`TestNowCommand`, `TestConvertCommand`, etc.)

## Workshop Context

This project intentionally contains bugs for participants to find and fix using Copilot CLI. The test suite has both passing tests (verifying working features) and failing tests (exposing bugs). Do not fix bugs unless explicitly asked — they are the learning material.
