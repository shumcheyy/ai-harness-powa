# Progress Tracker

This file helps us pick up where we left off in future sessions.
It records what we built, what we learned, and what comes next.

---

## Current milestone: Steps 0–3 — Skeleton + Single/Multi-file Harness + Subagents

### What was built (step by step)

#### Step 0 — Project skeleton and environment
- Created `pyproject.toml` with Python 3.11+ dependencies (`openai`, `pydantic`, `typer`, `rich`, etc.).
- Added `.env.example` and `.gitignore` so API keys stay out of source control.
- Set up Ruff linting and Pytest in `pyproject.toml`.
- Created virtual environment and installed the project in editable mode.

#### Step 1 — Single-agent harness
- Built `LLMClient` (`src/harness/llm.py`) to talk to OpenCode Go's OpenAI-compatible endpoint.
- Defined structured output models in `src/harness/models.py` (`Finding`, `FileReview`, `ReviewReport`).
- Created a base `Subagent` class (`src/harness/subagents/base.py`) with a consistent `review_file()` interface.
- Built the first working reviewer agent and verified it could read one file and return structured findings.

#### Step 2 — Multi-file harness
- Built `ReviewHarness` (`src/harness/harness.py`) to:
  - Walk a directory and discover `.py` files.
  - Read each file once and pass contents to agents.
  - Collect all findings into a single `ReviewReport`.
- Added Markdown and JSON report rendering (`_render_markdown`, `write_reports`).
- Added the Typer CLI (`src/harness/cli.py`) with `review` and `version` commands.

#### Step 3 — Specialized subagents
- Split the single reviewer into three focused subagents:
  - `SecurityReviewer` — finds vulnerabilities (secrets, injection, weak crypto, etc.).
  - `StyleReviewer` — finds maintainability issues (long functions, poor naming, etc.).
  - `TestReviewer` — finds testing gaps (missing tests, weak assertions, etc.).
- Each subagent has its own system prompt but shares the same `Finding` output schema.
- Created an intentionally vulnerable Flask app (`examples/vulnerable_app/`) as a test target.
- Added unit tests with a fake LLM client so CI does not need a real API key.

### Key decisions

- **Language:** Python 3.11+.
- **LLM provider:** OpenCode Go via OpenAI-compatible endpoint.
- **Default model:** `kimi-k2.7-code` for all subagents in this milestone.
- **Subagents can use LLM reasoning** in addition to provided file contents.
- **Output formats:** Markdown (human-readable) and JSON (machine-readable).
- **CLI name:** `harness`.
- **No real secret scanning tool yet** — security reviewer relies on LLM reasoning for now.

### Concepts learned so far

- **Harness / orchestrator:** A central controller that decides which subagent runs when and combines their results.
- **Subagent:** A specialized agent with a focused system prompt and responsibility.
- **Structured output:** Using Pydantic to force the LLM to return findings in a predictable shape.
- **Tool use (lightweight):** Subagents receive file contents and metadata; they do not yet call external tools, but they reason over real code.

### How to run

```bash
# Set your API key
cp .env.example .env
# Edit .env and add OPENCODE_GO_API_KEY

# Install the project
pip install -e ".[dev]"

# Run the harness against the sample app
harness review examples/vulnerable_app --output-dir reports
```


### What's next (Step 4 and beyond)

The project is intentionally built in milestones. Below is the plan for the remaining steps.

#### Step 4 — Real tool use
Give subagents access to actual tools instead of relying only on LLM reasoning:
- `read_file(path)` — already used indirectly; formalize as a tool.
- `grep_code(pattern)` — search the codebase for patterns (e.g., `eval(`, `md5(`).
- `run_tests()` — execute `pytest` and capture real output.
- `run_linter()` — run `ruff` or `pylint` and feed results to subagents.
- `check_secrets()` — run a basic regex scanner or `gitleaks` to find hardcoded secrets.

This reduces hallucination and teaches the agent how to combine LLM reasoning with real data.

#### Step 5 — Shared state / memory
Introduce a `ReviewState` object that persists across subagents:
- Track which files have been reviewed.
- Let subagents read findings from previous subagents (e.g., security findings inform test recommendations).
- Enable cross-file context (e.g., "this file imports from `auth.py`, which has a weak hash function").

This moves us from isolated agents to a collaborative agent system.

#### Step 6 — Evaluation and scoring
Add an evaluation layer so we can judge the quality of findings:
- Normalize severity levels across subagents.
- Add confidence scores to each finding.
- Add a false-positive likelihood score.
- Compute aggregate metrics: issues per file, security score, test coverage score.
- Compare harness output against known issues in `examples/vulnerable_app/`.

This teaches how to measure and improve an agent system over time.

#### Step 7 — Observability and tracing
Add visibility into what the harness is doing:
- Structured logging with `structlog`.
- Log every agent call: input file, model used, tokens consumed, latency, raw output.
- Generate a trace file per run.
- Optionally integrate OpenTelemetry-style spans.

This is essential for debugging multi-agent systems in production.

#### Step 8 — GitHub-ready polish and CI
Make the repo ready for public use:
- Finalize README with architecture diagrams and example reports.
- Add more vulnerable sample apps or languages.
- Expand test coverage.
- Configure GitHub Actions to use repository secrets for the API key if we add integration tests.
- Tag a `v0.1.0` release.

---

## Session notes

### Session 1 — 2026-06-21
- Defined the project: cybersecurity-focused AI code review harness.
- Agreed on Python, OpenCode Go API, Pydantic v2, and CLI name `harness`.
- Implemented Steps 0–3.
- Verified `harness review examples/vulnerable_app --dry-run` discovers 5 files.
- All unit tests pass (7/7) and Ruff linting passes.
- Used JSON-object response format for broad OpenAI-compatible endpoint support.
