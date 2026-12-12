"""Exercise QA checks against fabricated data without loading a model."""

from copy import deepcopy
import json
import unittest

from verify import latency, verify_row


CASE = {"id": "fixture", "question": "Does it return bytes?"}
MODEL = {"model": "fixture", "options": {"temperature": 0}}
SOURCE = {"id": "chunk-a", "url": "example.html#read", "name": "read",
          "signature": "read()", "source_text": "Returns bytes. Leaves the stream open."}
INDEX = {SOURCE["id"]: SOURCE}
QUOTE = "Returns bytes."


def fixture():
    excerpt = {"api": SOURCE["name"], "signature": SOURCE["signature"], "text": QUOTE}
    payload = {"question": CASE["question"], "excerpts": {"S1.1": excerpt}}
    call = {"path": "/api/chat", "request": {
        **MODEL, "stream": False, "messages": [
            {"role": "system", "content": "Choose evidence."},
            {"role": "user", "content": json.dumps(payload)},
        ],
    }, "response": {"message": {"content": '{"evidence_ids": ["S1.1"]}'}}, "error": None}
    return {"case": CASE, "contexts": [deepcopy(SOURCE)], "retrieved": [
        {"rank": 1, "chunk_id": SOURCE["id"], "name": SOURCE["name"], "url": SOURCE["url"],
         "text": SOURCE["source_text"]},
    ], "error": None, "seconds": {"total": 2.0}, "model_calls": [call], "answer": {
        "status": "answered", "claims": [
            {"source_id": "S1", "evidence_id": "S1.1", "chunk_id": SOURCE["id"],
             "url": SOURCE["url"], "quote": QUOTE, "start": 0, "end": len(QUOTE)},
        ],
    }}


class VerifyTest(unittest.TestCase):
    def test_accepts_exact_context_and_citation(self):
        verify_row(fixture(), CASE, INDEX, [SOURCE], MODEL)

    def test_detects_changed_context(self):
        row = fixture()
        row["contexts"][0]["source_text"] = "Returns str."
        with self.assertRaisesRegex(ValueError, "Oracle context"):
            verify_row(row, CASE, INDEX, [SOURCE], MODEL)

    def test_detects_projected_quote_mutation(self):
        row = fixture()
        row["answer"]["claims"][0]["quote"] = "Returns str."
        with self.assertRaisesRegex(ValueError, "exact source slice"):
            verify_row(row, CASE, INDEX, [SOURCE], MODEL)

    def test_detects_extra_model_input(self):
        row = fixture()
        message = row["model_calls"][0]["request"]["messages"][1]
        payload = json.loads(message["content"])
        payload["required_points"] = ["Returns bytes."]
        message["content"] = json.dumps(payload)
        with self.assertRaisesRegex(ValueError, "Unexpected Ollama prompt fields"):
            verify_row(row, CASE, INDEX, [SOURCE], MODEL)

    def test_p95_is_nearest_rank(self):
        self.assertEqual(latency(list(reversed(range(1, 41)))), {"count": 40, "p95": 38})


if __name__ == "__main__":
    unittest.main()
