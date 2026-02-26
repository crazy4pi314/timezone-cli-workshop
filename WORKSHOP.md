# GitHub Copilot CLI Workshop

**Duration:** 30 minutes | **Audience:** Advanced users of AI coding tools (Claude Code, Cursor, etc.)

> This workshop assumes you already use AI coding assistants daily. We'll focus on what makes GitHub Copilot CLI unique and how it compares to tools you already know.

---

## Prerequisites

- A GitHub account with an active [Copilot subscription](https://github.com/features/copilot/plans)
- This repository open in GitHub Codespaces (or local with `uv sync` completed)
- Copilot CLI installed (pre-installed in the Codespace)

Verify your setup:

```bash
copilot --version
uv run timezone-cli --help
uv run pytest -v    # expect 6 failures — that's intentional!
```

---

## Min 0–2: Welcome & Orientation

**Goal:** Understand what we're working with and why.

Launch Copilot CLI and orient yourself:

```bash
copilot
```

Try asking it:

> What does this project do? What's the test status?

**What to notice:**
- Copilot CLI reads `copilot-instructions.md` and repo context automatically
- It can run shell commands (like `pytest`) on your behalf with approval
- The conversational interface lets you iterate naturally

| Copilot CLI | Claude Code |
|---|---|
| Reads `.github/copilot-instructions.md`, `CLAUDE.md`, `AGENTS.md` | Reads `CLAUDE.md` |
| GitHub auth built-in | Requires separate API key |
| Ships with GitHub MCP server | No built-in MCP servers |

---

## Min 2–5: Modes & Basic Navigation

**Goal:** Learn the interaction modes and file referencing.

### Interaction Modes

Press **Shift+Tab** to cycle through modes:

- **Interactive** (default) — asks before every action
- **Plan** — creates a plan before coding (like Claude Code's "plan mode")
- **Autopilot** (experimental) — works autonomously until task is done

> **Try it:** Press Shift+Tab to switch to Plan mode, then back to Interactive.

### File References with `@`

Type `@` to mention specific files and include their contents in context:

> Look at @src/timezone_cli/cli.py and tell me what commands are available

| Copilot CLI | Claude Code |
|---|---|
| `@` to reference files | Files auto-included from project map |
| Shift+Tab to cycle modes | `/chat`, `/plan` slash commands |
| Ctrl+T to toggle reasoning display | `--verbose` flag for extended thinking |

---

## Min 5–10: Exploring the Codebase

**Goal:** Use Copilot CLI's agents to understand the project.

### The Explore Agent

Copilot CLI has **4 built-in sub-agents** it dispatches automatically:

| Agent | Purpose | Speed |
|---|---|---|
| **Explore** | Read-only codebase search (grep/glob/view) | ⚡ Fast |
| **Task** | Run commands (tests, builds, lints) | Medium |
| **General** | Full multi-step coding tasks | Slower |
| **Review** | Code review (bugs, security, logic only) | Medium |

Try asking:

> How does the `convert` command work? Walk me through the timezone conversion logic.

Then:

> Run the tests and summarize what's failing and why.

**What to notice:** Copilot automatically dispatches to the right agent — Explore for reading code, Task for running pytest.

| Copilot CLI | Claude Code |
|---|---|
| 4 specialized sub-agents dispatched automatically | Single agent, manual tool selection |
| `/tasks` to view background sub-agents | No built-in task viewer |
| Explore agent is safe for parallel execution | Sequential by default |

---

## Min 10–15: Bug Hunting & Fixing

**Goal:** Use Copilot CLI to debug failing tests and fix bugs.

### Bug 1: The Off-by-One Error

Start with the most obvious failure:

> The test `test_diff_same_timezone` expects "0.0h" but gets "1.0h". Can you find and fix this bug?

**What to notice:** Copilot reads the test, traces to the source, identifies the `+ 1` bug, and proposes a fix — all in one flow.

### Bug 2: Case-Sensitive Search

> Fix the failing `test_list_search_case_insensitive` test. The search for "america" should find "America/New_York".

### Bug 3: The DST Bug (Tricky!)

This one is subtle — a classic pytz pitfall:

> The `test_convert_dst_aware` test is failing because UTC times have unexpected minutes (like 16:56 instead of 17:00). What's causing this?

**What to notice:** Copilot should identify the `replace(tzinfo=...)` vs `localize()` issue — a real-world bug that trips up experienced Python developers.

### Use `/diff` to Review Your Changes

After fixing bugs, use the `/diff` command to see all changes:

```
/diff
```

| Copilot CLI | Claude Code |
|---|---|
| `/diff` shows changes with rich formatting | `git diff` or manual inspection |
| `/review` runs a dedicated code review agent | No built-in review agent |
| Preview every change before applying | Can apply changes without preview in auto-accept mode |

---

## Min 15–20: Building a New Feature with `/plan`

**Goal:** Use Plan mode to add a feature methodically.

### The `/plan` Command

Switch to Plan mode and request a new feature:

```
/plan
```

Then:

> Add a new `meeting` command that takes two timezone arguments and suggests 3 meeting times that fall within business hours (9 AM – 5 PM) in both timezones. Use rich tables for output.

**What to notice:**
- Copilot creates a structured plan with steps before writing code
- You can review, edit, and approve the plan
- Then it executes the plan step by step

After approving the plan, let Copilot implement it. Then verify:

```bash
uv run timezone-cli meeting US/Eastern Asia/Tokyo
```

| Copilot CLI | Claude Code |
|---|---|
| `/plan` creates plan before coding | Similar plan mode available |
| Plan is displayed and editable inline | Plan shown in conversation |
| Autopilot mode executes plan autonomously | Auto-accept mode for autonomous execution |

---

## Min 20–25: MCP Servers & Slash Commands

**Goal:** See the extensibility of Copilot CLI through MCP servers and power-user commands.

### MCP Server Configuration

View configured MCP servers:

```
/mcp
```

Copilot CLI ships with the **GitHub MCP server** built-in, giving it access to:
- Repository data, issues, PRs, workflows
- GitHub Actions logs and artifacts
- Code search across GitHub

Try:

> What are the open issues in this repo? Create a new issue for tracking the remaining bugs.

### The `/review` Command

Run the code review agent on your changes:

```
/review
```

This dispatches the **Review agent** — it only surfaces real issues (bugs, security vulnerabilities, logic errors), not style nits.

### The `/skills` Command

Skills are specialized capabilities that can be attached to your session:

```
/skills
```

| Copilot CLI | Claude Code |
|---|---|
| `/mcp` to manage MCP servers | `claude mcp add` from terminal |
| GitHub MCP built-in (repos, issues, PRs) | No built-in MCP servers |
| `/skills` for capability management | Tool use configured in settings |
| `/review` dedicated code review | No built-in review command |

---

## Min 25–28: Custom Agents & Configuration

**Goal:** Learn how to customize Copilot CLI for your team's workflow.

### Instruction Files

Copilot CLI reads instructions from multiple locations (in priority order):

1. `CLAUDE.md` / `AGENTS.md` (at git root — cross-tool compatible!)
2. `.github/copilot-instructions.md`
3. `.github/instructions/**/*.instructions.md`
4. `~/.copilot/copilot-instructions.md` (personal global)

> **Try it:** Open `.github/copilot-instructions.md` and ask Copilot what instructions it's following.

```
/instructions
```

### Custom Agents

Create specialized agents in `.github/agents/`:

```markdown
---
name: timezone-expert
description: Expert in timezone and datetime operations
tools:
  - grep
  - glob
  - view
  - edit
---

You are an expert in Python timezone handling. Always prefer `zoneinfo` over `pytz` for new code. When reviewing timezone code, check for common pitfalls: naive vs aware datetimes, DST transitions, and LMT offsets from `replace()`.
```

Then select it with `/agent`.

| Copilot CLI | Claude Code |
|---|---|
| `.github/agents/*.md` with frontmatter | `.claude/agents/*.md` |
| `/agent` to browse and select | `claude --agent` flag |
| `/instructions` to view active instructions | No equivalent command |
| Reads `CLAUDE.md` for cross-tool compat | Native `CLAUDE.md` support |

---

## Min 28–30: Wrap-Up & Comparison Summary

### Key Copilot CLI Commands Cheat Sheet

| Command | What It Does |
|---|---|
| `@file.py` | Include file contents in context |
| Shift+Tab | Cycle modes (Interactive → Plan → Autopilot) |
| `/plan` | Create implementation plan before coding |
| `/diff` | Review all changes made in session |
| `/review` | Run code review agent |
| `/mcp` | Manage MCP servers |
| `/skills` | Manage skills |
| `/agent` | Browse custom agents |
| `/share` | Share session as markdown/gist |
| `/model` | Switch AI model |
| `/fleet` | Enable parallel sub-agent execution |
| `/context` | View token usage |
| `/compact` | Compress conversation history |
| Ctrl+S | Run command while preserving your input |
| Alt+V | Paste an image (screenshot, diagram) |

### Head-to-Head Summary

| Feature | Copilot CLI | Claude Code |
|---|---|---|
| **Price** | $10/mo (Copilot Pro) | $20/mo (Claude Pro) |
| **Models** | Claude Sonnet 4.5, GPT-5, Gemini | Claude Sonnet/Opus/Haiku |
| **GitHub integration** | Built-in (auth, MCP, issues, PRs) | Manual MCP setup |
| **Sub-agents** | 4 built-in (Explore, Task, General, Review) | Single agent |
| **Plan mode** | `/plan` + Shift+Tab | Built-in plan mode |
| **Autonomous mode** | Autopilot (experimental) | Auto-accept |
| **Code review** | `/review` command | No built-in |
| **Image input** | Alt+V paste | Drag & drop or path reference |
| **Instruction files** | Multiple locations + cross-tool compat | `CLAUDE.md` |
| **Custom agents** | `.github/agents/` with frontmatter | `.claude/agents/` |
| **MCP servers** | Built-in GitHub MCP + custom | Custom only |
| **Context window** | ~200K tokens | Up to 1M tokens |
| **Session sharing** | `/share` to gist/markdown | No built-in sharing |
| **IDE integration** | `/ide` for VS Code | VS Code extension |

### When to Use Which?

- **Copilot CLI** excels at: GitHub-integrated workflows, multi-model selection, team standardization, code review
- **Claude Code** excels at: Large codebase reasoning, extended context, autonomous multi-step tasks, deep debugging
- **Both support**: MCP servers, custom agents, instruction files, plan-then-execute workflows

---

## Bonus: Things to Try After the Workshop

1. **Multi-MCP workflow:** Add the Azure DevOps MCP server and try cross-platform work item management
2. **Fleet mode:** Enable `/fleet` and compare how different models handle the same prompt
3. **Image input:** Take a screenshot of a design mockup, paste with Alt+V, and ask Copilot to implement it
4. **`/research`:** Use the deep research command to investigate a technical topic with web sources
5. **Custom agents:** Create a specialized agent for your team's stack in `.github/agents/`
