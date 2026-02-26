# 🕐 timezone-cli Workshop

A hands-on workshop project for learning [GitHub Copilot CLI](https://docs.github.com/copilot/concepts/agents/about-copilot-cli) through debugging and extending a real Python CLI tool.

**Duration:** 30 minutes | **Audience:** Developers experienced with AI coding tools | **Format:** Hands-on

## Quick Start

### Option A: GitHub Codespaces (recommended)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/crazy4pi314/timezone-cli-workshop)

Codespaces comes pre-configured with Python 3.12, uv, and Copilot CLI installed.

### Option B: Local Setup

```bash
git clone https://github.com/crazy4pi314/timezone-cli-workshop.git
cd timezone-cli-workshop
uv sync
```

## Try It Out

```bash
uv run timezone-cli now US/Eastern          # current time in a timezone
uv run timezone-cli convert 14:30 UTC Asia/Tokyo  # convert between zones
uv run timezone-cli list america            # search timezones
uv run timezone-cli diff US/Eastern US/Pacific    # time difference
```

## Run the Tests

```bash
uv run pytest -v
```

You'll notice some tests fail — that's intentional! The workshop walks you through using Copilot CLI to find and fix the bugs.

## Workshop Content

See **[WORKSHOP.md](WORKSHOP.md)** for the full 30-minute guided tutorial.

## Tech Stack

- **Python 3.12+** with [uv](https://docs.astral.sh/uv/) for project management
- **[click](https://click.palletsprojects.com/)** for CLI framework
- **[rich](https://rich.readthedocs.io/)** for terminal output formatting
- **[pytz](https://pypi.org/project/pytz/)** for timezone operations
- **[pytest](https://docs.pytest.org/)** for testing

## License

MIT

