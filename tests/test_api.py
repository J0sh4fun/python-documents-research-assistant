from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
import importlib
from importlib.util import find_spec
from io import StringIO
import json
import os
from pathlib import Path
from shutil import copytree
import socket
import sys
from tempfile import TemporaryDirectory
from threading import Event
from time import sleep
import unittest
from unittest.mock import patch

if not all(find_spec(name) for name in ("fastapi", "uvicorn", "faiss", "sentence_transformers")):
    raise unittest.SkipTest("requires the Python Docs serve dependencies")

from rag_project import answer, cli, retrieval
from rag_project.python_docs import snapshot, sync
from transformers import AutoTokenizer
from python_docs_test_support import DEV, MODEL, QUOTE, URLS, Encoder, Ollama, Tokenizer, documentation, request, serve_api


class Week3APITest(unittest.TestCase):
    def setUp(self):
        self.state = Path(self.enterContext(TemporaryDirectory())) / "state"
        self.ollama = Ollama()
        self.ollama_url = self.enterContext(self.ollama.serve())
        self.encoder = Encoder()
        retrieval.load_encoder.cache_clear()
        self.addCleanup(retrieval.load_encoder.cache_clear)
        self.enterContext(patch.object(retrieval, "SentenceTransformer", return_value=self.encoder))
        self.enterContext(patch.object(AutoTokenizer, "from_pretrained", return_value=Tokenizer()))
        self.enterContext(patch.object(answer, "OLLAMA_URL", self.ollama_url))
        self.enterContext(patch.object(answer, "OLLAMA_MODEL", MODEL))
        self.enterContext(patch.dict(os.environ, {
            "RAG_STATE_DIR": str(self.state), "RAG_MAX_QUESTION_LENGTH": "70",
            "RAG_REQUEST_TIMEOUT": "3", "HF_HUB_OFFLINE": "1",
        }))
        self.download = self.enterContext(patch.object(snapshot, "urlopen", side_effect=documentation(0)))

    def process(self):
        module = importlib.import_module("rag_project.api")
        return importlib.reload(module)

    def run_cli(self, *argv):
        stdout = StringIO()
        with patch.object(sys, "argv", ["rag-project", *map(str, argv)]), redirect_stdout(stdout):
            cli.main()
        return json.loads(stdout.getvalue())

    def ask(self, api_url, question, **options):
        return request(api_url, "/ask", json_body=dict(question=question, **options))

    def assert_error(self, response, status, error):
        code, body = response
        self.assertEqual(code, status, body)
        self.assertEqual(body, {"error": error, "detail": body["detail"]})
        self.assertIsInstance(body["detail"], str)
        self.assertTrue(body["detail"].strip())

    def assert_health(self, url, status, index_id):
        self.assertEqual(request(url, "/health"), (status, {
            "ready": status == 200, "model": MODEL, "retriever": "dense", "index_id": index_id,
        }))

    def assert_answer(self, response, index_id, citation_url, language):
        code, body = response
        self.assertEqual(code, 200, body)
        self.assertEqual((body["status"], body["language"], body["index_id"]),
                         ("answered", language, index_id))
        claim, = body["claims"]
        self.assertEqual((claim["source_id"], claim["evidence_id"], claim["url"], claim["quote"]),
                         ("S1", "S1.1", citation_url, QUOTE))
        path = self.state / "indexes" / index_id
        row = next(row for row in retrieval.read_rows(path / "chunks.jsonl")
                   if row["id"] == claim["chunk_id"])
        self.assertEqual(row["source_text"][claim["start"]:claim["end"]], claim["quote"])
        return body

    def test_cli_sync_api_rollover_preserves_in_flight_answer_and_restart(self):
        api = self.process()
        with patch.object(api, "RetrievalSession", wraps=retrieval.RetrievalSession) as load, serve_api(api.app) as url:
            self.assert_health(url, 503, None)
            self.assert_error(self.ask(url, DEV["dev-002"]), 503, "index_unavailable")
            first = self.run_cli("sync", "--offline")
            self.assertEqual((first["status"], first["new_embeddings"]), ("updated", 9))
            first_id = first["index_id"]
            pointer = self.state / "active.json"
            first_pointer = pointer.read_bytes()
            old_id, old_path = sync.active_index(self.state)
            self.assertEqual((old_id, old_path), (first_id, self.state / "indexes" / first_id))
            self.assertEqual(json.loads(first_pointer)["index_id"], first_id)
            old_files = {path.name: retrieval.digest(path) for path in old_path.iterdir() if path.is_file()}
            self.assert_health(url, 200, first_id)

            en = self.assert_answer(self.ask(url, DEV["dev-002"], language=None), first_id, URLS[0], "en")
            vi = self.assert_answer(self.ask(url, DEV["dev-001"]), first_id, URLS[0], "vi")
            for body, case in ((en, "dev-002"), (vi, "dev-001")):
                cli_body = self.run_cli("ask", old_path, DEV[case], "--offline")
                self.assertEqual(body, {**cli_body, "index_id": first_id})
            first_prompt = json.loads(self.ollama.chats[0]["messages"][1]["content"])
            self.assertEqual(set(first_prompt["excerpts"]), {"S1.1", "S2.1", "S3.1"})
            self.assertEqual(load.call_count, 1)

            encoded_before = len(self.encoder.passages)
            again = self.run_cli("sync", "--state-dir", self.state, "--offline")
            self.assertEqual((again["status"], again["index_id"], again["new_embeddings"]),
                             ("unchanged", first_id, 0))
            self.assertEqual(json.loads(pointer.read_bytes())["index_id"], first_id)
            self.assertEqual(len(self.encoder.passages), encoded_before)

            selecting, release = Event(), Event()

            def hold_old_answer(handler, payload):
                user = json.loads(payload["messages"][1]["content"])
                if payload["format"]["title"] == "EvidenceChoice" and user["question"] == "Read the old index.":
                    selecting.set()
                    release.wait(6)

            self.ollama.override = hold_old_answer
            with ThreadPoolExecutor(max_workers=1) as executor:
                in_flight = executor.submit(self.ask, url, "Read the old index.")
                try:
                    self.assertTrue(selecting.wait(3))
                    self.download.side_effect = documentation(1)
                    second = self.run_cli("sync", "--offline")
                    self.assertEqual((second["status"], second["new_embeddings"]), ("updated", 1))
                    second_id = second["index_id"]
                    self.assertNotEqual(second_id, first_id)
                    self.assertEqual(len(self.encoder.passages) - encoded_before, 1)
                    self.assert_answer(self.ask(url, DEV["dev-002"]), second_id, URLS[1], "en")
                    self.assert_health(url, 200, second_id)
                    self.assertFalse(in_flight.done())
                finally:
                    release.set()
                self.assert_answer(in_flight.result(timeout=5), first_id, URLS[0], "en")
            self.assertEqual(load.call_count, 2)
            self.assertEqual({path.name: retrieval.digest(path) for path in old_path.iterdir() if path.is_file()},
                             old_files)

            self.download.side_effect = documentation(1, invalid=True)
            current_pointer = pointer.read_bytes()
            current_path = self.state / "indexes" / second_id
            urls = {row["url"] for row in retrieval.read_rows(current_path / "chunks.jsonl")}
            self.assertIn(URLS[1], urls)
            self.assertNotIn(URLS[0], urls)
            current_files = {path.name: retrieval.digest(path) for path in current_path.iterdir() if path.is_file()}
            stderr = StringIO()
            with redirect_stderr(stderr), self.assertRaises(SystemExit) as failed:
                self.run_cli("sync", "--offline")
            self.assertNotEqual(failed.exception.code, 0)
            self.assertEqual(json.loads(stderr.getvalue())["error"], "sync_failed")
            self.assertEqual(pointer.read_bytes(), current_pointer)
            self.assertEqual({path.name: retrieval.digest(path) for path in current_path.iterdir() if path.is_file()},
                             current_files)
            after_failure = self.assert_answer(self.ask(url, DEV["dev-001"]), second_id, URLS[1], "vi")

        with serve_api(self.process().app) as restarted_url:
            self.assert_health(restarted_url, 200, second_id)
            after_restart = self.assert_answer(self.ask(restarted_url, DEV["dev-001"]), second_id, URLS[1], "vi")
            self.assertEqual(after_restart, after_failure)
        print("Week 3 fixture evidence", json.dumps({
            "initial": {**first, "url": URLS[0]},
            "unchanged": again,
            "rollover": {**second, "url": URLS[1]},
            "in_flight": {"index_id": first_id, "url": URLS[0]},
            "after_failure_and_restart": {"index_id": second_id, "url": URLS[1]},
        }))

    def test_input_business_statuses_readiness_and_upstream_errors(self):
        index_id = self.run_cli("sync")["index_id"]
        with serve_api(self.process().app) as url:
            bad_inputs = (
                b"{}", b"[]", b"null", b'{"question":', b'{"question":"\xff"}',
                b'{"question":3}', b'{"question":true}', b'{"question":null}',
                b'{"question":"  \\n"}', b'{"question":"a","language":"EN"}',
                b'{"question":"a","language":1}', b'{"question":"a","extra":false}',
                json.dumps({"question": "x" * 71}).encode(),
            )
            for body in bad_inputs:
                with self.subTest(body=body):
                    self.assert_error(request(url, "/ask", raw=body), 422, "invalid_input")
            self.assert_error(request(url, "/ask", raw=b'{"question":"a"}', content_type="text/plain"),
                              422, "invalid_input")
            self.assertEqual(self.ollama.tags, 0)
            self.assertEqual(self.ollama.chats, [])
            code, clarified = self.ask(url, "How should I read this?", language="en")
            self.assertEqual(code, 200)
            self.assertEqual(clarified, {
                "status": "needs_clarification", "language": "en", "claims": [],
                "message": "Do you want read text or read bytes?", "index_id": index_id,
            })
            code, insufficient = self.ask(url, "What is the weather?", language="vi")
            self.assertEqual((code, insufficient["status"], insufficient["language"], insufficient["claims"]),
                             (200, "insufficient_information", "vi", []))
            self.assertEqual(insufficient["index_id"], index_id)
            self.assertTrue(insufficient["message"])
            _, index = sync.active_index(self.state)
            for body, question in ((clarified, "How should I read this?"),
                                   (insufficient, "What is the weather?")):
                self.assertEqual(body, {
                    **self.run_cli("ask", index, question, "--language", body["language"], "--offline"),
                    "index_id": index_id,
                })
            self.assert_answer(self.ask(url, "x" * 70), index_id, URLS[0], "vi")
            self.assert_error(self.ask(url, "Give a bad citation."), 502, "citation_error")
            self.ollama.installed = False
            self.assert_health(url, 503, index_id)
            self.assert_error(self.ask(url, DEV["dev-002"]), 503, "ollama_unavailable")
            self.ollama.installed = True
            self.ollama.override = lambda handler, payload: handler.reply(b"<invalid JSON>") or True
            self.assert_error(self.ask(url, DEV["dev-002"]), 502, "ollama_error")
            self.ollama.override = lambda handler, payload: handler.reply({"message": {}}) or True
            self.assert_error(self.ask(url, DEV["dev-002"]), 502, "ollama_error")

    def test_health_requires_a_verified_index(self):
        index_id = self.run_cli("sync")["index_id"]
        _, path = sync.active_index(self.state)
        with serve_api(self.process().app) as url:
            self.assert_health(url, 200, index_id)
            bad_id = "corrupted-fixture"
            bad_path = path.parent / bad_id
            copytree(path, bad_path)
            with (bad_path / "chunks.jsonl").open("ab") as stream:
                stream.write(b"\n")
            pending = self.state / "pending.json"
            pending.write_text(json.dumps({"index_id": bad_id}), encoding="utf-8")
            pending.replace(self.state / "active.json")
            code, body = request(url, "/health")
            self.assertEqual((code, body["ready"], body["model"], body["retriever"]),
                             (503, False, MODEL, "dense"))
            self.assertIn(body["index_id"], (None, bad_id))
            self.assert_error(self.ask(url, DEV["dev-002"]), 503, "index_unavailable")

    def test_retries_just_one_transient_connection_failure_across_an_ask(self):
        index_id = self.run_cli("sync")["index_id"]

        def drop_first_and_third(handler, payload):
            if len(self.ollama.chats) in (1, 3):
                handler.connection.shutdown(socket.SHUT_RDWR)
                return True

        self.ollama.override = drop_first_and_third
        with serve_api(self.process().app) as url:
            self.assert_error(self.ask(url, DEV["dev-002"]), 503, "ollama_unavailable")
            self.assertEqual([payload["format"]["title"] for payload in self.ollama.chats],
                             ["EvidenceChoice", "EvidenceChoice", "Statement"])
            self.assert_answer(self.ask(url, DEV["dev-002"]), index_id, URLS[0], "en")

    def test_deadline_is_shared_across_generation_calls_and_includes_retrieval(self):
        self.run_cli("sync")
        self.ollama.override = lambda handler, payload: sleep(0.28)
        with patch.dict(os.environ, {"RAG_REQUEST_TIMEOUT": "0.48"}):
            api = self.process()
            with serve_api(api.app) as url:
                self.assert_health(url, 200, sync.active_index(self.state)[0])
                self.assert_error(self.ask(url, DEV["dev-002"]), 504, "timeout")
                self.assertEqual(len(self.ollama.chats), 2)

            entered, release, finished = Event(), Event(), Event()

            def block_retrieval(*args, **kwargs):
                entered.set()
                try:
                    release.wait(4)
                    return retrieval.RetrievalSession(*args, **kwargs)
                finally:
                    finished.set()

            api = self.process()
            with patch.object(api, "RetrievalSession", side_effect=block_retrieval):
                with serve_api(api.app) as url:
                    try:
                        self.assert_error(self.ask(url, DEV["dev-002"]), 504, "timeout")
                        self.assertTrue(entered.is_set())
                        self.assertFalse(finished.is_set())
                    finally:
                        release.set()
