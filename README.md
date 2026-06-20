# AI Harness Powa — Cybersecurity Code Review Harness

A learning project for **AI harness engineering** and **subagents**, focused on cybersecurity-style code review.

The goal is to understand, step by step, how to build a harness that coordinates multiple specialized AI subagents to review code, detect issues, and produce actionable reports.

---

## What this project demonstrates

| Concept | Where it lives |
|---|---|
| **Harness / Orchestrator** | `src/harness/harness.py` |
| **Subagents** | `src/harness/subagents/` |
| **Structured LLM output** | `src/harness/models.py` |
| **LLM provider wrapper** | `src/harness/llm.py` |
| **CLI** | `src/harness/cli.py` |
| **Vulnerable sample target** | `examples/vulnerable_app/` |

---

## How the harness works

```
┌─────────────────────────────────────────────┐
│  User runs:                                 │
│  harness review examples/vulnerable_app     │
└──────────────────┬──────────────────────────┘
                   ▼
┌─────────────────────────────────────────────┐
│  Harness scans the target directory          │
│  and finds Python files (.py)                │
└──────────────────┬──────────────────────────┘
                   ▼
┌─────────────────────────────────────────────┐
│  For each file, Harness calls subagents:     │
│  • SecurityReviewer                          │
│  • StyleReviewer                             │
│  • TestReviewer                              │
└──────────────────┬──────────────────────────┘
                   ▼
┌─────────────────────────────────────────────┐
│  Subagents return structured findings        │
│  (severity, description, fix suggestion)     │
└──────────────────┬──────────────────────────┘
                   ▼
┌─────────────────────────────────────────────┐
│  Harness combines findings and writes:       │
│  • report.md (human-readable)                │
│  • report.json (machine-readable)            │
└─────────────────────────────────────────────┘
```

### Subagents

| Subagent | Responsibility |
|---|---|
| `SecurityReviewer` | Finds vulnerabilities such as hardcoded secrets, injection risks, weak cryptography, unsafe deserialization, and missing input validation. |
| `StyleReviewer` | Finds code-quality issues such as long functions, poor naming, duplicated logic, and violation of Python conventions. |
| `TestReviewer` | Finds test-related issues such as missing tests, weak assertions, and untested critical paths. |

---

## Quick start

### 1. Clone and install

```bash
git clone <your-repo-url>
cd ai-harness-powa
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

### 2. Configure your API key

```bash
cp .env.example .env
```

Edit `.env` and add your OpenCode Go API key:

```env
OPENCODE_GO_API_KEY=your_api_key_here
```

> **Security note:** `.env` is listed in `.gitignore` so it will never be committed. For GitHub Actions, use repository secrets.

### 3. Run the harness

```bash
harness review examples/vulnerable_app --output-dir reports
```

This will create:

- `reports/report.md`
- `reports/report.json`

### 4. Run tests

```bash
pytest
```

---

## Project structure

```
ai-harness-powa/
├── README.md
├── PROGRESS.md                 # Tracks what we built and what is next
├── pyproject.toml
├── .env.example
├── .gitignore
├── examples/
│   └── vulnerable_app/         # Intentionally flawed code for testing
│       ├── app.py
│       ├── auth.py
│       ├── database.py
│       └── tests/
│           └── test_dummy.py
├── src/
│   └── harness/
│       ├── __init__.py
│       ├── cli.py              # Typer CLI
│       ├── harness.py          # Main orchestrator
│       ├── llm.py              # OpenCode Go client wrapper
│       ├── models.py           # Pydantic models
│       └── subagents/
│           ├── base.py
│           ├── security.py
│           ├── style.py
│           └── tests.py
├── tests/
│   ├── test_models.py
│   └── test_harness.py
└── .github/
    └── workflows/
        └── ci.yml
```

---

## Configuration

The harness reads the following environment variables from `.env`:

| Variable | Default | Description |
|---|---|---|
| `OPENCODE_GO_API_KEY` | *(required)* | Your OpenCode Go API key. |
| `OPENCODE_GO_BASE_URL` | `https://opencode.ai/zen/go/v1` | OpenAI-compatible endpoint. |
| `DEFAULT_MODEL` | `kimi-k2.7-code` | Model used by all subagents. |

---

## Roadmap

This project is intentionally built in milestones so each concept can be learned step by step.

- [x] **Step 0:** Project skeleton and environment.
- [x] **Step 1:** Single-agent harness.
- [x] **Step 2:** Multi-file harness.
- [x] **Step 3:** Specialized subagents + Markdown/JSON reports.
- [ ] **Step 4:** Real tool use (`grep_code`, `run_tests`, secret scanner).
- [ ] **Step 5:** Shared state / memory across subagents.
- [ ] **Step 6:** Evaluation and scoring.
- [ ] **Step 7:** Observability and tracing.
- [ ] **Step 8:** GitHub-ready polish and CI.

See [`PROGRESS.md`](PROGRESS.md) for detailed notes and open questions.

---

## Learning resources

- [OpenCode Docs](https://opencode.ai/docs)
- [OpenCode Go Docs](https://opencode.ai/docs/go/)
- [Pydantic v2 Docs](https://docs.pydantic.dev/latest/)
- [OpenAI Python SDK](https://github.com/openai/openai-python)

---

## License

MIT
