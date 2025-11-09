# ollama-option-a-docker

**All-in-Docker** local codegen on macOS (Apple Silicon) using:
- **Ollama** (inside a container) exposing an **OpenAI-compatible API** at `http://localhost:11434/v1`
- **codegen-service** (FastAPI) at `http://localhost:8080`

> Note: On macOS, GPU acceleration (Metal) does **not** pass through Docker, so the Ollama container will be slower than running Ollama natively. If you need speed, consider Option B (hybrid) and run Ollama on the host.

---

## Prereqs

- Docker Desktop on macOS (Apple Silicon)
- Internet access to pull the base image and model

---

## Quick Start

1) Bring up the stack
```bash
docker compose up -d
```

2) Pull a model into the **Ollama container**
```bash
make pull-model MODEL=qwen2.5-coder:7b
# faster alternative:
# make pull-model MODEL=qwen2.5-coder:3b
```

3) Smoke tests

Direct to OpenAI-compatible API:
```bash
bash scripts/test_ollama_api.sh
```

Through the FastAPI codegen-service:
```bash
bash scripts/test_codegen_service.sh
```

4) Tear down
```bash
docker compose down
```

---

## Endpoints

- **Ollama (OpenAI-compatible)**: `http://localhost:11434/v1`
- **Codegen Service (FastAPI)**: `http://localhost:8080`
  - `POST /complete` → `{ code, usage }`
  - `POST /infill`   → `{ code }`
  - `POST /refactor` → `{ code }`

---

## Compose layout

- **ollama**: containerized Ollama, volume `ollama:/root/.ollama` persists models
- **codegen-service**: FastAPI wrapper that forwards to Ollama via OpenAI API

Update defaults via environment variables in `docker-compose.yml` or the service Dockerfile:

- `OPENAI_BASE_URL` (default: `http://ollama:11434/v1`)
- `OPENAI_API_KEY` (ignored by Ollama; any string is OK)
- `DEFAULT_MODEL` (default: `qwen2.5-coder:7b`)
- `DEFAULT_LANGUAGE` (default: `python`)

---

## Make targets

```bash
make up          # docker compose up -d
make down        # docker compose down
make logs        # follow service logs
make pull-model  # pull a model into the ollama container (MODEL=...)
make test        # run both test scripts
```

---

## License

MIT
---

## Push to GitHub

```bash
# inside repo folder
git init
git branch -m main
git add .
git commit -m "init: all-in-docker ollama + codegen-service"
# create a new repo on GitHub first (or use gh CLI)
# gh repo create <your-username>/ollama-option-a-docker --public --source=. --remote=origin --push
git remote add origin git@github.com:<your-username>/ollama-option-a-docker.git
git push -u origin main
```

## GitHub Actions CI

This repo includes `.github/workflows/ci.yml` which runs:
- **Ruff** for linting
- **Pytest** with a **mocked OpenAI client** (no model download in CI)

You can extend the workflow to build/publish a Docker image for `codegen-service` if desired.
