# Repository Guidelines

## Project Structure

- `src/rag_project/` contains the bilingual Python Docs assistant. The CLI lives in `cli.py`, FastAPI in `api.py`, and the shared question workflow in `ask.py`. Use `retrieval.py` for search and ranking and `answer.py` for cited answers.
- `src/rag_project/python_docs/` handles snapshots, HTML extraction, chunking, and index synchronization.
- `tests/` holds automated tests and local fixtures. `evaluation/` contains benchmark datasets, scripts, and results. `docs/` contains design notes, release evidence, and the demo. Git ignores local snapshots, indexes, and scratch output under `data/`.

## Build, Test, and Development

Run commands from the repository root in a Python 3.11+ virtual environment. CI uses Python 3.12.

- `python -m pip install -e ".[test]"` installs the editable package and test dependencies.
- `python -m pytest -q -s -p no:cacheprovider` runs the suite with the same options as CI.
- `rag-project snapshot` fetches a docs snapshot and prints its manifest path. Pass that path to `rag-project build-index MANIFEST --output data/python-docs/indexes/local` to build a searchable index.
- `docker compose config --quiet` validates Compose configuration. `docker compose up -d --build` builds and starts the local API, Ollama, and sync stack. Check `GET /health` for readiness.

## Coding Style

Use four-space indentation, `snake_case` for Python modules and functions, `PascalCase` for classes, and `UPPER_CASE` for constants. Follow nearby code for type annotations and imports. Keep shared question behavior in `ask.py` so CLI and API callers use the same workflow.

## Testing

Pytest collects `unittest.TestCase` tests in `tests/test_*.py`. Name methods `test_*` and use local fixtures or mocks for model and service calls. Run a focused suite with `python -m pytest tests/test_api.py -q`. CI runs with Hugging Face and Transformers offline. Tune on `evaluation/dev.jsonl` and reserve `evaluation/test.jsonl` for evaluation after configuration is frozen.

## Commits and Pull Requests

Use a concise imperative subject. History includes scoped prefixes such as `feat(retrieval):` and `fix(extract):` alongside plain imperative subjects. In the PR, describe the change, link the relevant issue when available, and list the verification commands and results. Include benchmark evidence for retrieval or answer-quality changes.
