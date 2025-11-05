# Multi-Agent Coding, Testing, and Debugging Automation (LangGraph)

This project implements a pragmatic multi-agent system for automated coding, testing, and debugging using LangGraph. It orchestrates specialized agents (Planner, Coder, Tester, Debugger, Reviewer) over a shared state to iteratively deliver working code and passing tests.

## Features
- Planner creates a step-by-step plan and acceptance criteria
- Coder writes/edits files using a constrained toolset
- Tester runs unit tests and static checks (pytest, ruff, mypy optional)
- Debugger analyzes failures and proposes fixes
- Reviewer ensures the result matches acceptance criteria before completion
- Deterministic orchestration using LangGraph with guardrails and timeouts
- CLI to run against a target path

## Requirements
- Python 3.10+
- **LLM Provider** (choose one):
  - **Ollama** (recommended for local use, no API key needed) - [Download Ollama](https://ollama.ai/)
  - OpenAI API key (`OPENAI_API_KEY`)
  - Google API key (`GOOGLE_API_KEY`)

## Quickstart

### Option 1: Using Ollama (Local, Recommended)

```bash
# 1. Install Ollama from https://ollama.ai/ and download a model
# Windows: Download and install Ollama.exe, then run:
ollama pull llama3.2

# 2. Install Python dependencies
python -m venv .venv
.\.venv\Scripts\Activate.ps1  # Windows PowerShell
python -m pip install -U pip
pip install -r requirements.txt

# 3. Run (Ollama is used by default if no API keys are set)
python -m src.mas.cli --task "Add a function and tests" --target ./workspace/example_project
```

### Option 2: Using OpenAI

```bash
# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
pip install -r requirements.txt

# Set env vars
$env:OPENAI_API_KEY = "sk-..."
$env:OPENAI_MODEL = "gpt-4o-mini"

# Run example
python -m src.mas.cli --task "Add a function and tests" --target ./workspace/example_project
```

## Configuration

Environment variables (`.env` file or system env vars):

**LLM Provider Settings:**
- `MAS_PROVIDER` - Explicitly set provider: `ollama`, `openai`, or `google` (default: auto-detect)
- `OLLAMA_BASE_URL` - Ollama server URL (default: `http://localhost:11434`)
- `OLLAMA_MODEL` - Model name for Ollama (default: `llama3.2`)
- `OPENAI_API_KEY`, `OPENAI_MODEL` - For OpenAI (default model: `gpt-4o-mini`)
- `GOOGLE_API_KEY`, `GOOGLE_MODEL` - For Google Gemini (default model: `gemini-1.5-pro`)

**System Settings:**
- `MAS_MAX_STEPS` - Maximum workflow steps (default: 8)
- `MAS_TIMEOUT_SECONDS` - Timeout in seconds (default: 600)

**Provider Selection Priority:**
1. `MAS_PROVIDER` environment variable (if set)
2. `OLLAMA_BASE_URL` is set or Ollama is running locally
3. `GOOGLE_API_KEY` is set
4. `OPENAI_API_KEY` is set
5. Default: Ollama (if available)

## Recommended Ollama Models

For coding tasks, we recommend:
- `llama3.2` (3B) - Fast, good for simple tasks
- `llama3.1:8b` - Better quality, moderate speed
- `codellama:13b` - Specialized for code generation
- `deepseek-coder:6.7b` - Excellent code understanding

Download a model:
```bash
ollama pull llama3.2
```

## Architecture
- `agents/`: Planner, Coder, Tester, Debugger, Reviewer
- `tools/`: File operations, test runner, static checks
- `graph.py`: LangGraph state and orchestration
- `cli.py`: Command-line entrypoint

## Notes
- Static analyzers (ruff, mypy) are optional and won’t fail if not configured.
- The system edits only inside the provided `--target` path.
- You can adapt `models.py` to use different providers (OpenAI, Azure OpenAI, etc.).

