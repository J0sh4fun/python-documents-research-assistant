"""Serve the shared Python Docs ask workflow over HTTP."""
import asyncio
import errno
from http.client import HTTPException as UpstreamHTTPException
import json
import logging
from math import isfinite
import os
from pathlib import Path
import socket
from threading import Lock
from time import monotonic
from typing import Literal
from urllib.error import HTTPError, URLError
from urllib.request import Request as OllamaRequest, urlopen

from fastapi import APIRouter, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from pydantic import BaseModel, ConfigDict, Field, field_validator
from starlette.exceptions import HTTPException

from . import answer
from .ask import ask as ask_question
from .python_docs.sync import active_index
from .retrieval import RetrievalSession


STATE_DIR = Path(os.environ.get("RAG_STATE_DIR", "data/python-docs"))
STRICT_EVIDENCE = os.environ.get("RAG_STRICT_EVIDENCE") == "1"
MAX_QUESTION_LENGTH = int(os.environ.get("RAG_MAX_QUESTION_LENGTH", "2000"))
REQUEST_TIMEOUT = float(os.environ.get("RAG_REQUEST_TIMEOUT", "180"))
if MAX_QUESTION_LENGTH < 1 or not isfinite(REQUEST_TIMEOUT) or REQUEST_TIMEOUT <= 0:
    raise ValueError("Set a positive RAG_MAX_QUESTION_LENGTH and a finite positive RAG_REQUEST_TIMEOUT")

logger = logging.getLogger(__name__)


class Question(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    question: str = Field(min_length=1, max_length=MAX_QUESTION_LENGTH)
    language: Literal["vi", "en"] | None = None

    @field_validator("question")
    @classmethod
    def nonblank(cls, value):
        if not value.strip():
            raise ValueError("Supply a nonblank question")
        value.encode("utf-8")
        return value


class IndexUnavailable(Exception):
    def __init__(self, index_id=None):
        self.index_id = index_id


class SessionCache:
    def __init__(self):
        self.lock = Lock()
        self.entry = None

    def resolve(self):
        # Resolve the pointer inside the lock so two reloads cannot publish out of order.
        with self.lock:
            index_id = None
            try:
                active = active_index(STATE_DIR)
                if active is not None:
                    index_id, path = active
                    if self.entry is None or self.entry[0] != active:
                        self.entry = (active, RetrievalSession(path))
                    return index_id, self.entry[1]
            except Exception as exc:
                logger.warning("Unable to open the active Python Docs index: %s", exc)
                raise IndexUnavailable(index_id) from exc
            raise IndexUnavailable()


class OllamaUnavailable(answer.OllamaError):
    """Ollama could not serve the configured model."""


class OllamaTransport:
    def __init__(self, deadline):
        self.deadline = deadline
        self.retry_available = True

    def __call__(self, path, payload=None):
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        request = OllamaRequest(answer.OLLAMA_URL + path, data=data,
                                headers={"Content-Type": "application/json"})
        while True:
            remaining = self.deadline - monotonic()
            if remaining <= 0:
                raise TimeoutError()
            try:
                with urlopen(request, timeout=remaining) as response:
                    result = json.load(response)
                if monotonic() >= self.deadline:
                    raise TimeoutError()
                return result
            except HTTPError as exc:
                exc.close()
                error = OllamaUnavailable if exc.code in {404, 503} else answer.OllamaError
                raise error(f"Ollama HTTP {exc.code}") from exc
            except OSError as exc:
                reason = exc.reason if isinstance(exc, URLError) else exc
                if isinstance(reason, TimeoutError):
                    raise TimeoutError() from exc
                transient = isinstance(reason, ConnectionError) or getattr(reason, "errno", None) in {
                    errno.EHOSTUNREACH, errno.ENETUNREACH, socket.EAI_AGAIN,
                }
                if self.retry_available and transient:
                    self.retry_available = False
                    continue
                raise OllamaUnavailable("Could not connect to Ollama") from exc
            except (UpstreamHTTPException, ValueError) as exc:
                raise answer.OllamaError("Ollama returned a malformed response") from exc

    def require_model(self):
        result = self("/api/tags")
        models = result.get("models") if isinstance(result, dict) else None
        if not isinstance(models, list) or any(
            not isinstance(model, dict) or not isinstance(model.get("name"), str) for model in models
        ):
            raise answer.OllamaError("Ollama returned a malformed list of models")
        if not any(model["name"] == answer.OLLAMA_MODEL for model in models):
            raise OllamaUnavailable("Ollama model is unavailable")


def error_response(status, error, detail):
    return JSONResponse({"error": error, "detail": detail}, status_code=status)


def invalid_input_response():
    return error_response(422, "invalid_input",
                          f"Supply a nonblank question of at most {MAX_QUESTION_LENGTH} characters "
                          "and an optional language of vi or en.")


class AskDeadlineRoute(APIRoute):
    def get_route_handler(self):
        route_handler = super().get_route_handler()

        async def handle(request):
            request.state.deadline = monotonic() + REQUEST_TIMEOUT
            try:
                # Include request body reading, validation and response construction in the budget.
                async with asyncio.timeout(REQUEST_TIMEOUT):
                    return await route_handler(request)
            except TimeoutError:
                return error_response(504, "timeout", "The request exceeded its time limit.")
            except HTTPException as exc:
                if exc.status_code != 400:
                    raise
                return invalid_input_response()

        return handle


app = FastAPI()
ask_router = APIRouter(route_class=AskDeadlineRoute)
sessions = SessionCache()


@app.exception_handler(RequestValidationError)
async def invalid_input(request, exc):
    return invalid_input_response()


def run_ask(body, deadline):
    index_id, session = sessions.resolve()
    transport = OllamaTransport(deadline)
    transport.require_model()
    result = ask_question(session, body.question, body.language, strict_evidence=STRICT_EVIDENCE,
                          ollama_transport=transport)
    return {**result, "index_id": index_id}


@ask_router.post("/ask")
async def ask(body: Question, request: Request):
    try:
        return await asyncio.to_thread(run_ask, body, request.state.deadline)
    except IndexUnavailable:
        return error_response(503, "index_unavailable", "The active Python Docs index is unavailable.")
    except OllamaUnavailable:
        return error_response(503, "ollama_unavailable", "The configured Ollama model is unavailable.")
    except answer.CitationError:
        return error_response(502, "citation_error", "The generated answer cited invalid evidence.")
    except answer.OllamaError:
        return error_response(502, "ollama_error", "Ollama failed to return a valid response.")


app.include_router(ask_router)


@app.get("/health")
async def health():
    index_id = None
    ready = False
    try:
        transport = OllamaTransport(monotonic() + REQUEST_TIMEOUT)
        async with asyncio.timeout(REQUEST_TIMEOUT):
            index_id, _ = await asyncio.to_thread(sessions.resolve)
            await asyncio.to_thread(transport.require_model)
        ready = True
    except IndexUnavailable as exc:
        index_id = exc.index_id
    except (answer.OllamaError, TimeoutError):
        pass
    return JSONResponse({"ready": ready, "model": answer.OLLAMA_MODEL,
                         "retriever": "dense", "index_id": index_id}, status_code=200 if ready else 503)
