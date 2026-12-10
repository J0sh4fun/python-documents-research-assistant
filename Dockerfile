FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    PIP_NO_CACHE_DIR=1
WORKDIR /app

# Install the CPU wheel first so dependency resolution can reuse it.
RUN python -m pip install --index-url https://download.pytorch.org/whl/cpu torch

COPY pyproject.toml ./
COPY src/ ./src/
RUN python -m pip install '.[serve]'

CMD ["uvicorn", "rag_project.api:app", "--host", "0.0.0.0", "--port", "8000"]
