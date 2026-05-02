# LegalAI

AI-powered legal document review agent that analyzes uploaded PDF, PPT, DOCX files for compliance issues, risks, and legal concerns.

## Features

- 📄 Document review for PDF, PPTX, DOCX formats
- 🤖 LangGraph-based multi-step review workflow
- 🌐 **API mode** — REST API via FastAPI
- 🔗 **A2A mode** — Agent-to-Agent protocol for multi-agent systems
- 📊 Structured issue reporting with severity levels and risk scoring

## Quick Start

```bash
# 1. Copy env template and fill in secrets
cp .env.example .env

# 2. Install dependencies
make dev-install

# 3. Start API server (http://localhost:8000)
make run-api

# 4. Start A2A server (http://localhost:8001)
make run-a2a
```

## Project Structure

```
legalai/
├── app/
│   ├── core/
│   │   ├── config.py       # Settings (pydantic-settings)
│   │   └── logging.py      # Structured logging (structlog)
│   ├── apis/
│   │   └── review.py       # FastAPI router: /api/v1/review
│   ├── model/
│   │   └── review_graph.py # LangGraph review workflow
│   ├── schema/
│   │   └── review.py       # Pydantic schemas
│   ├── main.py             # API mode entry point
│   ├── a2a.py              # A2A mode entry point
│   └── cli.py              # CLI dispatcher (--mode api|a2a)
├── tests/
│   ├── unit/               # Unit tests
│   └── integration/        # Integration tests
├── evals/
│   └── review_eval.py      # Evaluation harness
├── pyproject.toml
├── Makefile
└── .env.example
```

## Make Commands

```bash
make help           # Show all commands
make run-api        # Start REST API (port 8000)
make run-a2a        # Start A2A server (port 8001)
make test           # Run tests
make test-cov       # Tests with coverage
make evals          # Run eval harness
make lint           # Ruff lint
make format         # Ruff format
make typecheck      # mypy type checks
make check          # All code quality checks
make clean          # Remove caches
```

## API Endpoints

### API Mode (`http://localhost:8000`)

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/api/v1/review/upload` | Upload & review a document file |
| `POST` | `/api/v1/review/text` | Review pre-extracted text |
| `GET` | `/docs` | Swagger UI |

### A2A Mode (`http://localhost:8001`)

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `GET` | `/.well-known/agent-card` | Agent capability discovery |
| `POST` | `/tasks/send` | Submit a review task |
| `GET` | `/docs` | Swagger UI |

## Tech Stack

- **Python** 3.13
- **FastAPI** — REST API framework
- **LangGraph** — Agent/workflow orchestration
- **LangChain OpenAI** — LLM integration
- **Pydantic v2** — Data validation & settings
- **structlog** — Structured logging
- **uv** — Package & environment management
- **ruff** — Linting & formatting
- **mypy** — Static type checking
- **pytest** — Testing
