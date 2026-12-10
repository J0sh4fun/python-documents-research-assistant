"""Deterministic fixtures for Python Docs integration tests."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import socket
from threading import Thread
from time import monotonic, sleep
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zipfile import ZipFile, ZipInfo

import numpy as np
import uvicorn

from rag_project.python_docs import snapshot


MODEL = "week3-fixture:latest"
PAGE = "https://docs.python.org/3.14/library/shutil.html"
URLS = (PAGE + "#shutil.copy2", PAGE + "#shutil.copy2-revised")
QUOTE = "Copy file contents and preserve the modification time where supported."
ARCHIVE = "https://docs.python.org/3.14/archives/python-3.14-docs-html.zip"
DEV_FILE = Path(__file__).resolve().parents[1] / "evaluation" / "dev.jsonl"
DEV = {case["id"]: case["question"] for case in map(
    json.loads, DEV_FILE.read_text(encoding="utf-8").splitlines()
)}


class Tokenizer:
    model_max_length = 512

    def encode(self, text, **kwargs):
        return text.split()


class Encoder:
    def __init__(self):
        self.passages = []

    def encode(self, texts, **kwargs):
        if all(text.startswith("passage: ") for text in texts):
            self.passages.extend(texts)
        return np.array([
            (1, 0) if text.startswith("query: ") or QUOTE in text else (0, 1)
            for text in texts
        ], dtype=np.float32)


def documentation(version, *, invalid=False):
    """Return the listing and all eight pages of a reproducible miniature snapshot."""
    number = f"3.14.{10 + version}"
    listing = (
        f'<html lang="en"><title>Python {number} documentation</title>'
        f'<a href="{ARCHIVE}">HTML ZIP</a></html>'
    )
    archive = BytesIO()
    with ZipFile(archive, "w") as bundle:
        for module in snapshot.MODULES:
            content = f"Read about {module} in this example."
            if version and module == "os":
                content = "A new description for the operating system module."
            section = ""
            if module == "shutil":
                anchor = URLS[version].split("#")[1]
                section = f'<section id="{anchor}"><h2>Copy file metadata</h2><p>{QUOTE}</p></section>'
            label = "unexpected" if invalid and module == "csv" else module
            html = (
                f'<html lang="en"><title>{module} — Fixture — Python {number} documentation</title>'
                f'<main><section id="module-{label}"><h1>{module}</h1><p>{content}</p>'
                f'{section}</section></main></html>'
            )
            bundle.writestr(ZipInfo(f"library/{module}.html"), html)
    files = {snapshot.DOWNLOAD: listing.encode(), ARCHIVE: archive.getvalue()}

    def download(url, timeout):
        return BytesIO(files[url])

    return download


def request(url, path, *, json_body=None, raw=None, content_type="application/json"):
    data = json.dumps(json_body).encode() if json_body is not None else raw
    req = Request(url + path, data=data, headers={"Content-Type": content_type})
    try:
        response = urlopen(req, timeout=8)
    except HTTPError as error:
        response = error
    with response:
        return response.status, json.load(response)


@contextmanager
def serve_api(app):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        address = f"http://127.0.0.1:{listener.getsockname()[1]}"
        server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
        thread = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()
        try:
            deadline = monotonic() + 8
            while not server.started:
                if not thread.is_alive() or monotonic() >= deadline:
                    raise RuntimeError("The fixture API did not start")
                sleep(0.01)
            yield address
        finally:
            server.should_exit = True
            thread.join(8)
            if thread.is_alive():
                raise RuntimeError("The fixture API did not stop")


class Ollama:
    def __init__(self):
        self.installed = True
        self.chats = []
        self.tags = 0
        self.override = lambda handler, payload: None

    def respond(self, payload):
        user = json.loads(payload["messages"][1]["content"])
        question = user["question"]
        match payload["format"]["title"]:
            case "EvidenceChoice":
                options = ["read text", "read bytes"] if question == "How should I read this?" else []
                ids = [] if options or question == "What is the weather?" else ["S1.1"]
                if question == "Give a bad citation.":
                    ids = ["S9.9"]
                content = dict(evidence_ids=ids, clarification_options=options)
            case "Statement":
                system = payload["messages"][0]["content"]
                statement = ("Sao chép tệp và giữ thời gian sửa đổi nếu nền tảng hỗ trợ."
                             if "Vietnamese" in system else QUOTE)
                content = {"answer": statement}
            case "LegacyVerdict":
                content = {"reason": "The answer follows the excerpt.", "decision": "complete"}
            case title:
                raise AssertionError(f"Unexpected Ollama schema {title}")
        return {"message": {"content": json.dumps(content)}}

    @contextmanager
    def serve(self):
        fixture = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                pass

            def reply(self, data, status=200):
                body = data if isinstance(data, bytes) else json.dumps(data).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                try:
                    self.wfile.write(body)
                except ConnectionError:
                    pass  # The API may have closed a request at its deadline.

            def do_GET(self):
                if self.path == "/api/tags":
                    fixture.tags += 1
                    return self.reply({"models": [
                        {"name": MODEL, "model": MODEL}
                    ] if fixture.installed else [{"name": "other:latest", "model": "other:latest"}]})
                self.reply({"error": "unknown path"}, 404)

            def do_POST(self):
                payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                fixture.chats.append(payload)
                if not fixture.override(self, payload):
                    self.reply(fixture.respond(payload))

        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
            thread.start()
            try:
                yield f"http://127.0.0.1:{server.server_address[1]}"
            finally:
                server.shutdown()
                thread.join()
