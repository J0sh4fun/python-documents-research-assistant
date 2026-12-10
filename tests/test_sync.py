from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr
from importlib.util import find_spec
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import patch

if not all(find_spec(name) for name in ("uvicorn", "filelock", "faiss", "sentence_transformers")):
    raise unittest.SkipTest("requires the Python Docs serve dependencies")

from rag_project import cli, retrieval
from rag_project.python_docs import snapshot, sync
from transformers import AutoTokenizer
from python_docs_test_support import Encoder, Tokenizer, documentation


class StopScheduler(Exception):
    pass


class Week3SyncTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.state = self.root / "state"
        self.encoder = Encoder()
        retrieval.load_encoder.cache_clear()
        self.addCleanup(retrieval.load_encoder.cache_clear)
        self.enterContext(patch.object(retrieval, "SentenceTransformer", return_value=self.encoder))
        self.enterContext(patch.object(AutoTokenizer, "from_pretrained", return_value=Tokenizer()))
        self.download = self.enterContext(patch.object(snapshot, "urlopen", side_effect=documentation(0)))

    def test_seed_accepts_a_matching_verified_pair_and_rejects_mismatch(self):
        source = self.root / "source"
        manifest = snapshot.collect(source)
        build = self.root / "build"
        retrieval.build_index(manifest, build)
        runner = dict(seed_index=build, seed_manifest=manifest)
        encoded = list(self.encoder.passages)
        self.download.reset_mock()
        self.download.side_effect = AssertionError("Seed import made a network request")
        first = sync.sync_once(self.state, **runner)
        self.assertEqual((first["status"], first["new_embeddings"]), ("updated", 0))
        index_id, path = sync.active_index(self.state)
        self.assertEqual(index_id, first["index_id"])
        self.assertEqual(retrieval.load_index(path)[0], retrieval.load_index(build)[0])
        again = sync.sync_once(self.state, **runner)
        self.assertEqual((again["status"], again["index_id"], again["new_embeddings"]),
                         ("unchanged", index_id, 0))
        with self.assertRaises(ValueError):
            sync.sync_once(self.state, seed_index=build)
        self.download.assert_not_called()
        self.assertEqual(self.encoder.passages, encoded)

        self.download.side_effect = documentation(1)
        different_manifest = snapshot.collect(source)
        previous = (self.state / "active.json").read_bytes()
        with self.assertRaises(ValueError):
            sync.sync_once(self.state, seed_index=build, seed_manifest=different_manifest)
        self.assertEqual((self.state / "active.json").read_bytes(), previous)
        self.assertEqual(list(path.parent.iterdir()), [path])

    def test_active_pointer_rejects_unsafe_basenames(self):
        self.assertIsNone(sync.active_index(self.state))
        self.state.mkdir()
        pointer = self.state / "active.json"
        for index_id in ("", ".", "..", "../elsewhere", "a/b", "a\\b", "C:other", None):
            with self.subTest(index_id=index_id):
                pointer.write_text(json.dumps({"index_id": index_id}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    sync.active_index(self.state)

    def test_scheduler_and_manual_sync_share_the_same_lock(self):
        entered, release = Event(), Event()
        download = documentation(0)

        def hold_download(url, timeout):
            if url == snapshot.DOWNLOAD:
                entered.set()
                if not release.wait(5):
                    raise TimeoutError("The test did not release the sync writer")
            return download(url, timeout)

        def stop(delay):
            raise StopScheduler()

        def schedule():
            with self.assertRaises(StopScheduler):
                sync.run_scheduler(self.state, clock=lambda: 1000, sleep=stop)

        self.download.side_effect = hold_download
        with ThreadPoolExecutor(max_workers=1) as executor:
            active_writer = executor.submit(schedule)
            try:
                self.assertTrue(entered.wait(4))
                self.assertEqual(sync.sync_once(self.state), {
                    "status": "busy", "index_id": None, "new_embeddings": 0,
                })
                self.assertIsNone(sync.active_index(self.state))
            finally:
                release.set()
            active_writer.result(timeout=5)
        self.assertIsNotNone(sync.active_index(self.state))

    def test_scheduler_runs_when_due_retries_failures_and_survives_restart(self):
        week = 7 * 24 * 60 * 60
        now = 1_800_000_000
        waits, published = [], []
        self.download.side_effect = OSError("fixture download failed")

        def sleep(delay):
            nonlocal now
            waits.append(delay)
            published.append(sync.active_index(self.state))
            if len(waits) == 3:
                raise StopScheduler()
            self.download.side_effect = documentation(len(waits) - 1)
            now += delay

        with self.assertLogs("rag_project.python_docs.sync", level="ERROR") as logs:
            with self.assertRaises(StopScheduler):
                sync.run_scheduler(self.state, clock=lambda: now, sleep=sleep)
        self.assertIn("fixture download failed", "\n".join(logs.output))
        self.assertGreater(waits[0], 0)
        self.assertLess(waits[0], week)
        self.assertEqual(waits[1:], [week, week])
        self.assertIsNone(published[0])
        first, second = published[1:]
        self.assertNotEqual(first[0], second[0])
        self.assertTrue(first[1].is_dir())

        def stop_on_wait(delay):
            self.assertEqual(delay, week - 60)
            raise StopScheduler()

        self.download.reset_mock()
        with self.assertRaises(StopScheduler):
            sync.run_scheduler(self.state, clock=lambda: now + 60, sleep=stop_on_wait)
        self.download.assert_not_called()
        self.assertEqual(sync.active_index(self.state), second)

    def test_cli_rejects_partial_seed_and_watch_with_seed(self):
        for args in (
            ["--seed-index", "index"],
            ["--seed-manifest", "manifest.json"],
            ["--watch", "--seed-manifest", "manifest.json", "--seed-index", "index"],
        ):
            with self.subTest(args=args), patch.object(sys, "argv", ["rag-project", "sync", *args]):
                with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as failure:
                    cli.main()
                self.assertEqual(failure.exception.code, 2)
