# GitHub Copilot CLI Workshop

**Duration:** 30 minutes | **Audience:** Agentic Coding Workshop attendees (Day 2)

> After yesterday's deep dive into agent-first development, prompt iteration, and multi-agent workflows, today we put those ideas into practice with GitHub Copilot CLI. You'll use the same strategies — agent-first on every task, resetting prompts when stuck, designing environments for agents — but now with a new tool and a real buggy codebase.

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

## Min 0–2: Agent-First from the Start

**Goal:** Apply yesterday's agent-first mindset immediately — let the agent orient *itself*.

Yesterday Tola challenged us to go 100% agent-first, even for tasks we could do manually. Let's start that way. Launch Copilot CLI and let it figure out the project:

```bash
copilot
```

Don't read the README first. Instead, ask the agent:

> What does this project do? Run the tests and tell me what's working and what's broken.

**What to notice:**
- Copilot CLI reads `copilot-instructions.md` and repo context automatically — this is the **instruction file scoping** we discussed yesterday
- It dispatches to specialized sub-agents (Explore for reading, Task for running tests) — built-in agent teams
- Compare how it orients itself vs. how Claude Code would approach the same prompt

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

## Min 5–10: Sub-Agents in Action

**Goal:** See Copilot CLI's built-in agent teams — the same concept we explored yesterday, but baked into the tool.

### Built-in Sub-Agent Architecture

Remember yesterday's discussions about agent teams outperforming single agents? Copilot CLI ships with **4 specialized sub-agents** that it orchestrates automatically:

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

**What to notice:** Copilot automatically dispatches to the right agent — no manual coordination needed. Compare this to the orchestration workers and agent dashboards discussed yesterday. Use `/tasks` to see sub-agents in flight.

| Copilot CLI | Claude Code |
|---|---|
| 4 specialized sub-agents dispatched automatically | Single agent, manual tool selection |
| `/tasks` to view background sub-agents | No built-in task viewer |
| Explore agent is safe for parallel execution | Sequential by default |

---

## Min 10–15: Bug Hunting with Prompt Iteration

**Goal:** Apply Tola's prompt reset strategy — when an agent struggles, reset entirely and try a different prompt rather than chaining corrections.

### The Experiment

You know there are bugs in this codebase (the tests told you). Now you'll fix them **agent-first**, deliberately practicing the prompt iteration loop from yesterday:

1. **Try a prompt** — give the agent a clear ask
2. **Evaluate the result** — did it find the root cause? Did it fix the right thing?
3. **If it struggles, reset and rephrase** — don't chain 5 follow-ups. Start fresh with a better prompt.

### Bug 1: The Off-by-One Error

Start with the most obvious failure:

> The test `test_diff_same_timezone` expects "0.0h" but gets "1.0h". Can you find and fix this bug?

**What to notice:** Copilot reads the test, traces to the source, identifies the `+ 1` bug, and proposes a fix — all in one flow.

### Bug 2: Case-Sensitive Search

> Fix the failing `test_list_search_case_insensitive` test. The search for "america" should find "America/New_York".

### Bug 3: The DST Bug — Practice Prompt Reset

This one is subtle — a classic pytz pitfall. Try your first prompt:

> The `test_convert_dst_aware` test is failing because UTC times have unexpected minutes (like 16:56 instead of 17:00). What's causing this?

If the agent goes down the wrong path (e.g., suggests rounding or string formatting fixes instead of finding the `replace()` vs `localize()` root cause):

**Don't keep steering it.** Start a new session (`/clear`) and try a different prompt:

> The convert command uses `datetime.replace(tzinfo=...)` for timezone assignment. This is a known pytz antipattern. Find where this happens and fix it to use `localize()` instead.

**Reflect:** Which prompt got to the root cause faster? This is exactly the prompt iteration skill Tola described yesterday — the failure itself is the learning.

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

## Min 25–28: Instruction File Scoping & Custom Agents

**Goal:** Apply yesterday's lesson on scoping instruction files — global vs repo vs directory — to customize Copilot CLI's behavior.

### Instruction File Hierarchy

Yesterday we discussed how instruction files should be **scoped carefully** to avoid overwhelming agents with irrelevant context. Copilot CLI supports this with a layered hierarchy:

| Scope | Location | Use Case |
|---|---|---|
| **Global** (all repos) | `~/.copilot/copilot-instructions.md` | Personal preferences, coding style |
| **Repo-wide** | `.github/copilot-instructions.md` | Project conventions, build commands |
| **Cross-tool** | `CLAUDE.md` / `AGENTS.md` (git root) | Instructions that work in Claude Code too |
| **Directory-scoped** | `.github/instructions/**/*.instructions.md` | Module-specific rules |

> **Try it:** Check what instructions the agent is already following:

```
/instructions
```

> **Exercise:** Open `.github/copilot-instructions.md` and notice how it's scoped — it only tells the agent about *this project's* conventions. Now think: what would you put in a **global** instruction file vs. this repo-level one?

### Making the Environment Agent-Friendly

Yesterday's workshop emphasized that we should design environments *for agents*, not just humans. Look at this project through that lens:

> Review this project's structure. What makes it easy or hard for an agent to work with? Suggest improvements to make it more agent-friendly.

Good agent-friendly patterns already in this project:
- Single-file CLI (`cli.py`) — small context window footprint
- Test classes grouped by command — agents can target specific test groups
- `copilot-instructions.md` with build commands — agent knows how to run things

What could be better? Ask the agent:

> What test or build commands should I add to `copilot-instructions.md` to help you work more effectively in this repo?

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

## Fleet Mode: Multi-Agent Parallel Execution

**Goal:** Put yesterday's multi-agent insights into practice. Several attendees reported success using agent teams for PR review — fleet mode is the built-in version of that pattern.

### What Is Fleet Mode?

Fleet mode lets Copilot CLI run sub-agents across **different models in parallel** — the orchestration pattern we discussed yesterday, but built into the tool. Instead of manually coordinating agent teams, Copilot handles dispatch, monitoring, and merging.

Enable it:

```
/fleet
```

### Demo: Fix Two Bugs at Once

With fleet mode enabled, try:

> Fix both the case-sensitive search bug in the `list` command AND the off-by-one error in the `diff` command. Work on them in parallel.

**What to notice:**
- Copilot dispatches two sub-agents concurrently — you can see them with `/tasks`
- Each sub-agent can use a different model (check with `/model` beforehand)
- Results come back as both agents finish, and changes are merged

### When Fleet Mode Shines

Yesterday attendees found that subagent teams work best for tasks that decompose cleanly. Same principle applies here:

- **Large refactors** — different agents handle different files simultaneously
- **Test + implement** — one agent writes tests while another writes implementation
- **Multi-language** — different models may excel at different languages
- **PR review + fix** — one agent reviews while another fixes (the pattern several teams tried yesterday)

```
/tasks    # view running sub-agents and their status
```

| Copilot CLI | Claude Code |
|---|---|
| `/fleet` for parallel multi-model execution | No multi-model parallel mode |
| `/tasks` to monitor sub-agents | No sub-agent task viewer |
| Mix models per sub-task (Sonnet + GPT-5) | Single model per session |
| Built-in agent orchestration | Manual parallelism only |

---

## WorkIQ: Microsoft 365 Integration

**Goal:** See how the WorkIQ skill connects Copilot CLI to your workplace data — emails, meetings, Teams messages, and documents.

### What Is WorkIQ?

WorkIQ is an MCP-based skill that gives Copilot CLI access to **Microsoft 365 Copilot** data. It bridges the gap between your code and your workplace context.

### Setting It Up

Enable the WorkIQ skill:

```
/skills
```

Select **WorkIQ** from the list. You'll need to accept the EULA on first use.

### Demo: From Meeting Notes to Code

Try asking workplace-context questions directly from your terminal:

> What meetings do I have this week that are related to timezone or internationalization work?

Then combine workplace context with coding:

> Check my recent emails about the timezone feature requirements. Based on those requirements, what additional commands should we add to the CLI?

### Demo: Teams → GitHub Issue Pipeline

One of the most powerful patterns — pull context from Teams conversations and turn them into actionable code work:

> What did my team discuss in the last Teams conversation about the timezone project? Create a GitHub issue summarizing the action items.

### Real-World Patterns

| Prompt | What It Does |
|---|---|
| "What are Sarah's priorities this week?" | Pulls from emails, calendar, Teams |
| "Find documents shared about the API redesign" | Searches SharePoint/OneDrive |
| "What was decided in yesterday's standup?" | Pulls Teams meeting notes |
| "Who is working on the deployment pipeline?" | Cross-references org data |

**What to notice:**
- WorkIQ queries M365 Copilot — it searches emails, calendar, Teams, SharePoint, and OneDrive
- Results come back as structured data that Copilot CLI can act on
- You can chain WorkIQ queries with GitHub actions (e.g., meeting notes → issue → branch → PR)

| Copilot CLI | Claude Code |
|---|---|
| WorkIQ skill for M365 integration | No workplace data integration |
| `/skills` to manage capabilities | Tool configuration in settings |
| Email → code pipeline in one session | Requires manual context switching |
| Org graph and people search | No org awareness |

---

## Deep Research: Investigating with `/research`

**Goal:** Use Copilot CLI's research mode to run deep investigations combining GitHub search and web sources — without leaving your terminal.

### What Is `/research`?

The `/research` command launches a dedicated research agent that searches GitHub repositories, the web, and your codebase to produce a comprehensive report on a topic. It's designed for questions that need more than a quick answer — think "investigation" rather than "lookup."

```
/research
```

### Demo: Research a Better Approach

After fixing the DST bug (the `replace()` vs `localize()` issue), use research to dig deeper:

> Research the best practices for timezone handling in Python in 2026. Should we migrate from pytz to zoneinfo? What are the tradeoffs, and which major projects have already migrated?

**What to notice:**
- The research agent searches GitHub repos, issues, and the web autonomously
- It produces a structured report with sources and citations
- The report can be shared with `/share` — great for team knowledge sharing

### Demo: Explore a Library Before Adding It

Before adding a new dependency, research it:

> Research the `whenever` Python library for timezone handling. How does it compare to pytz and zoneinfo? Is it production-ready? What do maintainers and users say?

### When to Use `/research` vs. Just Asking

| Use `/research` for... | Just ask Copilot for... |
|---|---|
| Multi-source investigations | Quick factual questions |
| Comparing libraries/approaches | "How do I do X?" |
| Understanding ecosystem trends | Code generation |
| Due diligence on dependencies | Debugging help |

### Sharing Research

After a research report is generated, share it with your team:

```
/share
```

This exports the report as a markdown file or GitHub gist — useful for architecture decision records (ADRs) or team discussions.

| Copilot CLI | Claude Code |
|---|---|
| `/research` dedicated deep research mode | No built-in research mode |
| Searches GitHub + web automatically | Web search via tool use only |
| Structured reports with citations | Conversation-based responses |
| `/share` to export as gist/markdown | No built-in sharing |

---

## Azure DevOps MCP Server Setup

**Goal:** Connect Copilot CLI to Azure DevOps so you can manage work items, query pipelines, and interact with ADO repos — all from the terminal.

### Prerequisites

- **Azure CLI** installed and authenticated (`az login`)
- **Node.js** 20+ (for `npx`)
- Access to an Azure DevOps organization

### Option A: Interactive Setup (Easiest)

From inside Copilot CLI:

```
/mcp add
```

When prompted:
- **Server name:** `azure`
- **Command:** `npx -y @azure/mcp@latest server start`

Copilot saves this to your MCP config automatically.

### Option B: Manual Config File

This project already includes a repo-level config at `.copilot/mcp-config.json`:

```json
{
  "mcpServers": {
    "azure": {
      "type": "local",
      "command": "npx",
      "args": ["-y", "@azure/mcp@latest", "server", "start"]
    }
  }
}
```

For **user-level** config (applies to all projects), create `~/.copilot/mcp-config.json` with the same content.

### Authenticating

The Azure MCP server uses your Azure CLI credentials. Make sure you're logged in:

```bash
az login
```

For Azure DevOps specifically, you may need to set your default organization:

```bash
az devops configure --defaults organization=https://dev.azure.com/YOUR_ORG
```

### Demo: Work Items from Your Terminal

Once configured, verify the MCP server is connected:

```
/mcp
```

Then try querying your Azure DevOps data:

> Show me the active work items assigned to me in Azure DevOps.

> What are the top priority bugs in the current sprint?

### Demo: Pipeline to Code Loop

Combine ADO pipelines with code fixes:

> Check the latest pipeline run status. If there are failures, look at the logs and suggest fixes.

### Demo: Cross-MCP Workflow (GitHub + Azure DevOps)

The real power comes from combining MCP servers. With both GitHub and Azure MCP active:

> Look at my assigned Azure DevOps work items. For the highest priority one, create a GitHub branch and start implementing it.

> Sync the status of this GitHub PR back to the linked Azure DevOps work item.

### Real-World ADO Prompts

| Prompt | What It Does |
|---|---|
| "List my active work items" | Queries ADO boards for your assignments |
| "What failed in the last pipeline run?" | Pulls pipeline logs and identifies failures |
| "Create a work item for the search bug" | Creates a new bug/task in ADO |
| "Show sprint burndown status" | Queries sprint metrics |
| "Link this PR to work item #1234" | Cross-references GitHub and ADO |

| Copilot CLI | Claude Code |
|---|---|
| Azure MCP built-in via `@azure/mcp` | No Azure DevOps integration |
| `/mcp add` for interactive setup | Manual MCP configuration |
| GitHub + Azure MCP in same session | Single MCP server focus |
| Pipeline logs → code fix in one flow | Requires manual context switching |

---

## Wrap-Up & Day 1 → Day 2 Reflection

### Connecting the Dots

Yesterday's workshop gave us the *principles*. Today we applied them with a specific tool:

| Day 1 Principle | Day 2 Practice |
|---|---|
| Go 100% agent-first | Used Copilot CLI for every task, even orientation |
| Reset prompts, don't chain corrections | Tried different prompts for the DST bug |
| Scope instruction files carefully | Explored Copilot's 4-level instruction hierarchy |
| Design environments for agents | Evaluated and improved this project's agent-friendliness |
| Agent teams > single agents | Used fleet mode and built-in sub-agents |
| Failures are data | Compared prompt approaches and learned from each |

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
| `/tasks` | View running sub-agents and background tasks |
| `/skills` | Manage skills (WorkIQ, etc.) |
| `/research` | Deep research with GitHub + web sources |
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
| **Fleet mode** | `/fleet` parallel multi-model execution | No equivalent |
| **Workplace data** | WorkIQ skill (M365 emails, meetings, Teams) | No workplace integration |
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

## Bonus: Continue the Experiment

Yesterday's workshop emphasized sharing what works and what breaks. Here are ways to keep experimenting:

1. **Prompt journal:** Try the same bug fix with 3 different opening prompts. Which gets to the root cause fastest?
2. **Cross-tool comparison:** Fix a bug with Copilot CLI, then try the same bug with Claude Code. Compare the agent reasoning.
3. **Instruction file experiment:** Write a directory-scoped instruction file for `tests/` that tells the agent about test conventions. Does it improve test-related prompts?
4. **Fleet mode stress test:** Enable `/fleet` and ask it to fix all remaining bugs in parallel. Watch how it decomposes and coordinates.
5. **Custom agent:** Create a `timezone-expert` agent in `.github/agents/` and compare its performance to the default agent on the DST bug.
6. **Image input:** Take a screenshot of a design mockup, paste with Alt+V, and ask Copilot to implement it
7. **WorkIQ pipeline:** Use WorkIQ to pull meeting action items, then have Copilot create GitHub issues from them — all in one session
