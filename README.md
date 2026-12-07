# AI Open Toolkit

> **About the name.** Part of the AI Open family: Platform, Training, Toolkit and Starter.
> The family was first called AI Circus, a nod to Monty Python's Flying Circus, so the
> repository paths and the `ai-circus` package keep that name.

**Part of AI Open: open, governed AI, written for humans and agents.**

**The compact reference backend of the AI Open family:** one small Python package that
shows the project conventions applied to a GenAI backend (a RAG retriever, two agent demos and a
few AI tools), plus a curated [landscape](reference/landscape.md) of tools beyond the course.

---

[![Latest release](https://img.shields.io/github/v/tag/angelmtenor/ai-circus?sort=semver&label=release&color=22C55E)](CHANGELOG.md)
[![CI](https://github.com/angelmtenor/ai-circus/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/angelmtenor/ai-circus/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.14-3776AB?logo=python&logoColor=white)
[![License: MIT](https://img.shields.io/badge/license-MIT-22C55E)](LICENSE)
[![Contributor Covenant](https://img.shields.io/badge/Contributor%20Covenant-2.1-4baaaa.svg)](CODE_OF_CONDUCT.md)

📖 **Documentation website:** [angelmtenor.github.io/ai-circus](https://angelmtenor.github.io/ai-circus/)

---

## Part of the AI Open family

Four open-source repositories, each with one job:

| Repository | Its job | Start here when… |
|---|---|---|
| 🎪 [AI Open Platform](https://github.com/angelmtenor/ai-circus-framework) ([website](https://angelmtenor.github.io/ai-circus-framework/)) | The running platform: multi-tenant ML, RAG and agents with governance, on Kubernetes | you want the **same ideas at full scale** |
| 🎓 [AI Open Training](https://github.com/angelmtenor/ai-open-training) ([website](https://angelmtenor.github.io/ai-open-training/)) | The course: 18 modules in four levels, from your development environment to a capstone on Kubernetes | you want to **learn** AI engineering step by step |
| 🧰 **AI Open Toolkit** (this repo) | A small reference backend you can read in an afternoon (RAG retriever, two agent demos), and the tool landscape | you want a **compact example** of the conventions on GenAI code |
| 🧩 [AI Open Starter](https://github.com/angelmtenor/ai-circus-template) ([website](https://angelmtenor.github.io/ai-circus-template/)) | The cookiecutter template: a new Python project that passes `make check` from its first minute | you want to **start** a project |

This repo used to hold a learning itinerary in `reference/`; the course now covers it, and
[reference/README.md](reference/README.md) says where each topic went. It also used to be the
source the Starter (then ai-circus-template) was distilled from. The Starter and the Platform have
moved on since: they are the place for new conventions, and this repo follows them. The Platform's
RAG scenario that used to index these notes now indexes the course modules.

---

## What's inside

| Path | What it shows |
|---|---|
| [`settings.yaml`](settings.yaml) → `src/ai_circus/data_model.py` | One declarative source of configuration, generated into a validated `pydantic-settings` model and `.env.example`; CI fails on drift |
| [`src/ai_circus/models.py`](src/ai_circus/models.py) | `get_llm` / `get_embeddings` for OpenAI or Google, chosen by configuration |
| [`src/ai_circus/assistants/retriever.py`](src/ai_circus/assistants/retriever.py) | A FAISS retriever (optionally hybrid) over chunked documents |
| [`src/ai_circus/assistants/sample_assistant.py`](src/ai_circus/assistants/sample_assistant.py) | Intent detection and document Q&A as a LangGraph graph |
| [`src/ai_circus/assistants/sample_agentic_assistant.py`](src/ai_circus/assistants/sample_agentic_assistant.py) | The same demo with the OpenAI Agents SDK: agents as tools, and handoffs |
| [`src/ai_circus/tools/`](src/ai_circus/tools/) | Small AI tools: commit-message generation from the staged diff, API-key checks |
| [`scenarios/python_development/`](scenarios/python_development/) | Sample documents the demos index |
| [`reference/landscape.md`](reference/landscape.md) | Tools and reading beyond the course: IaC, explainability, the data science toolbox, the GenAI landscape |

The engineering around it is the same as in the Starter and the Platform: `uv`, `ruff`,
`pyrefly`, `pytest` with a coverage floor, `pre-commit` (with `gitleaks`), `make check` with a CVE
audit (`uv audit`), a multi-stage non-root `Dockerfile`, and CI with SHA-pinned actions, a
full-history secret scan, a Trivy image scan with an SBOM, and commitlint.

---

## 🖥️ Prerequisites: development environment

Production is Linux, so development should be too. This repo targets **Ubuntu 24.04 LTS or
newer (26.04 LTS recommended)**, the same as the course and the Platform: native, in WSL on
Windows, on a remote VM, or in the VS Code Dev Container (`.devcontainer/`). macOS works too.

The course's [module 00](https://angelmtenor.github.io/ai-open-training/modules/00-environment.html)
walks through each option. To provision a fresh Ubuntu machine with this repo's scripts:

```bash
sudo ./.devcontainer/setup_sudo.sh   # one-time root setup: packages, timezone, optional GPU/CUDA (--gpu)
source .devcontainer/setup_user.sh   # per-user setup: git config, uv, Node via nvm, shell prompt (must be sourced)
```

Then install [Docker Engine](https://docs.docker.com/engine/install/ubuntu/). Both scripts are
idempotent.

---

## 🚀 Quick start

```bash
make setup    # Initialize venv, .env, generate settings, and verify environment
make check    # QA (pre-commit, config drift, uv audit) and tests
make run      # Run the main application
```

To verify everything end-to-end before a commit:

```bash
make all      # clean -> setup -> check -> run
```

---

## Configuration

`settings.yaml` is the single source of truth for settings.

1. `make setup` creates your `.env` from `.env.example`.
2. Fill in `OPENAI_API_KEY` or `GEMINI_API_KEY` (and `LLM_PROVIDER`) in `.env`.
3. The application validates them at start-up with Pydantic.

---

## Common workflows

| Command | Description |
|---|---|
| `make clean` | Remove `.venv`, caches, and artifacts (with `.env` backup) |
| `make setup` | Full environment initialization and verification |
| `make check` | Run `qa` and `test` |
| `make qa` | pre-commit hooks (ruff, pyrefly, gitleaks, checkmake), config drift check, `uv audit` |
| `make test` | Run the pytest suite with the coverage floor |
| `make run` | Execute the main application |
| `make all` | Full end-to-end verification pipeline |
| `make update` | Upgrade lockfile, sync deps, update pre-commit hooks |
| `make docs` / `make docs-build` | Serve the documentation website locally / strict build, as CI does |

### AI tools

| Command | Description |
|---|---|
| `make ai-hello-world` | Log system info and greet using your configured LLM provider (no LLM call) |
| `make ai-check-api-keys` | Validate that configured API keys actually work |
| `make ai-commit` | Generate a commit message from staged changes |
| `make ai-sample-assistant` | Run the sample single-turn assistant (LangGraph) |
| `make ai-sample-agentic` | Run the sample tool-using agentic assistant (OpenAI Agents SDK) |
| `make ai-app` | Run the main application (alias for `make run`) |

Each target is a thin wrapper around a `uv run` console script, declared under
`[project.scripts]` in [pyproject.toml](pyproject.toml), e.g. `uv run ai-hello-world`.

---

## Versioning

Releases follow [Semantic Versioning](https://semver.org/) and git-flow; each one is tagged and
listed in the [CHANGELOG](CHANGELOG.md). Since v1.0.0 the public surface is the `make` targets, the
console scripts in `pyproject.toml` and the `settings.yaml` format.

---

## Contributing

- Read [AGENTS.md](AGENTS.md) for the rules every contributor (human or coding agent) follows.
- Review the [Style Guide](styleguide.md) for commit message and coding conventions.
- See [Contributing Guidelines](CONTRIBUTING.md) for the workflow and submission process.
- Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).
