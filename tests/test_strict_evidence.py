from contextlib import redirect_stdout
import importlib
from importlib.util import find_spec
from io import StringIO
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

if not all(find_spec(name) for name in ("faiss", "sentence_transformers", "fastapi", "httpx")):
    raise unittest.SkipTest("requires the Python Docs test dependencies")

from fastapi.testclient import TestClient

from evaluation import evaluate
from rag_project import answer, api, cli, retrieval


JSON_PAGE = "https://docs.python.org/3.14/library/json.html"
DUMP_REQUIREMENT = "Explain the json.dump destination and that its write method must accept str."
DUMPS_REQUIREMENT = "Explain that json.dumps returns a JSON formatted str."
DUMP_DESTINATION = (
    "Serialize obj as a JSON formatted stream to fp (a .write()-supporting file-like object) using this "
    "Python-to-JSON conversion table."
)
DUMP_STR = (
    "fp (file-like object) – The file-like object obj will be serialized to. "
    "The json module always produces str objects, not bytes objects, therefore fp.write() must support str input."
)
DUMPS_STR = "Serialize obj to a JSON formatted str using this conversion table."


def source(api_name, text, score, *, part=1):
    params = "obj, fp" if api_name == "json.dump" else "obj"
    return dict(id=f"{api_name}:{part}", name=api_name, kind="function", signature=f"{api_name}({params})",
                url=f"{JSON_PAGE}#{api_name}", source_text=text), score


DUMP = source("json.dump", f"{DUMP_DESTINATION}\n\n{DUMP_STR}", 1.0)
DUMPS = source("json.dumps", DUMPS_STR, 0.9)
DUMP_WITHOUT_STR = source("json.dump", DUMP_DESTINATION, 1.0)
DUMP_DISTRACTOR = source("json.dump", "If sort_keys is true, then dictionaries are sorted by key.", 0.8, part=2)
QUESTIONS = {
    "comparison-en": ("Compare json.dump and json.dumps. Which writes to a file-like object, "
                      "what must its write method accept, and which returns a string?"),
    "comparison-vi": ("So sánh json.dump và json.dumps. Hàm nào ghi vào đối tượng giống tệp, "
                      "phương thức write phải nhận kiểu nào và hàm nào trả về chuỗi?"),
    "comparison-grouped": "How does the output of json.dump versus json.dumps differ?",
    "missing": ("How do json.dump and json.dumps differ in output? Explain what the file-like object's "
                "write method must accept and what json.dumps returns."),
    "clarify-en": "I need temporary storage. What should I create?",
    "clarify-vi": "Tôi cần chỗ tạm. Dùng gì?",
    "outside": "Which pandas.read_csv option lets me read only a subset of columns?",
}
EXPECTATIONS = {
    "comparison-en": ("en", "answerable", "answered"),
    "comparison-vi": ("vi", "answerable", "answered"),
    "comparison-grouped": ("en", "answerable", "answered"),
    "missing": ("en", "answerable", "insufficient_information"),
    "clarify-en": ("en", "ambiguous", "needs_clarification"),
    "clarify-vi": ("vi", "ambiguous", "needs_clarification"),
    "outside": ("en", "out_of_scope", "insufficient_information"),
}


class StrictEvidenceEntryPointTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(importlib.reload, api)
        self.enterContext(patch.dict(os.environ, {"RAG_STRICT_EVIDENCE": "1"}))
        importlib.reload(api)
        self.index_id = "strict-fixture"
        self.directory = Path(self.enterContext(TemporaryDirectory()))
        self.index = self.directory / "index"
        self.session = Mock(metadata={"id": self.index_id})
        self.session.rank.side_effect = self.rank
        self.enterContext(patch.object(retrieval, "RetrievalSession", return_value=self.session))
        self.enterContext(patch.object(retrieval, "encode"))
        self.enterContext(patch.object(api.sessions, "resolve", return_value=(self.index_id, self.session)))
        self.enterContext(patch.object(answer, "evidence_scores", side_effect=lambda q, units: dict.fromkeys(units, 1)))
        self.enterContext(patch.object(answer, "urlopen", side_effect=self.ollama))
        self.enterContext(patch.object(api, "urlopen", side_effect=self.ollama))

    def rank(self, question, *, trace=False):
        key = self.question_id(question)
        dump = DUMP_WITHOUT_STR if key == "missing" else DUMP
        hits = [dump, DUMPS, DUMP_DISTRACTOR]
        return hits, {"dense": hits} if trace else {}

    def question_id(self, question):
        return next(key for key, value in QUESTIONS.items() if question == value)

    def ollama(self, request, *, timeout):
        path = request.selector
        if path == "/api/version":
            reply = {"version": "fixture"}
        elif path == "/api/tags":
            reply = {"models": [{"name": answer.OLLAMA_MODEL, "digest": "fixture"}]}
        elif path == "/api/generate":
            reply = {"done": True}
        else:
            self.assertEqual(path, "/api/chat")
            payload = json.loads(request.data)
            user = json.loads(payload["messages"][1]["content"])
            content = self.chat(payload["format"]["title"], user)
            reply = {"message": {"content": json.dumps(content)}}
        return StringIO(json.dumps(reply))

    def chat(self, schema, user):
        key = self.question_id(user["question"])
        language, case_type, _ = EXPECTATIONS[key]
        if schema == "QuestionPlan":
            if case_type == "ambiguous":
                missing, choices = (("loại chỗ lưu tạm", ["một tệp tạm", "một thư mục tạm"]) if language == "vi"
                                    else ("the type of temporary storage", ["a temporary file", "a temporary directory"]))
                return dict(route="clarify", requirements=[], missing_detail=missing, choices=choices)
            if case_type == "out_of_scope":
                return dict(route="outside", requirements=[], missing_detail="", choices=[])
            requirements = [DUMP_REQUIREMENT, DUMPS_REQUIREMENT]
            if key == "comparison-grouped":
                requirements = ["Explain how the output destination and types of json.dump and json.dumps differ."]
            return dict(route="answer", requirements=requirements, missing_detail="", choices=[])

        self.assertEqual(case_type, "answerable")
        if schema == "Draft":
            if len(user["requirements"]) != 2:
                # Neither source can prove the entire comparison on its own.
                return dict(claims=[])
            excerpts = user["excerpts"]

            def reference(api_name, text):
                matches = [ref for ref, excerpt in excerpts.items()
                           if excerpt["api"] == api_name and text in excerpt["text"]]
                self.assertTrue(matches, (api_name, text, excerpts))
                return min(matches, key=lambda ref: len(excerpts[ref]["text"]))

            dump_quote = DUMP_DESTINATION if key == "missing" else "fp.write() must support str input."
            dump_ref = reference("json.dump", dump_quote)
            dumps_ref = reference("json.dumps", DUMPS_STR)
            statements = (
                ("json.dump ghi vào đối tượng giống tệp có phương thức write nhận str.",
                 "json.dumps trả về chuỗi str định dạng JSON.")
                if language == "vi" else
                ("json.dump writes to a file-like object whose write method must accept str.",
                 "json.dumps returns a JSON formatted str.")
            )
            return dict(claims=[dict(requirement_id=identifier, evidence_id=ref, answer=statement)
                                for identifier, ref, statement in zip(user["requirements"],
                                                                      (dump_ref, dumps_ref), statements)])

        self.assertEqual(schema, "Verification")
        verdicts = []
        for item in user["items"]:
            text = item["evidence"]["text"]
            if item["evidence"]["api"] == "json.dump":
                basis = "fp.write() must support str input."
                decision = "supported" if basis in text else "insufficient"
                if decision == "insufficient":
                    basis = "The object must support write but its accepted type is missing."
            else:
                self.assertEqual(text, DUMPS_STR)
                decision = "supported"
                basis = "Serialize obj to a JSON formatted str"
            verdicts.append(dict(requirement_id=item["requirement_id"], decision=decision, basis=basis))
        return dict(verdicts=verdicts, coverage="complete")

    def grading(self, case_type):
        if case_type == "ambiguous":
            return {"clarify": "Ask whether the user needs a temporary file or a temporary directory."}
        if case_type == "out_of_scope":
            return {"scope_reason": "pandas is outside this corpus."}
        return {"required_points": [DUMP_REQUIREMENT, DUMPS_REQUIREMENT], "evidence_any_of": [{"all_of": [
            {"page": JSON_PAGE, "anchor": "json.dump"}, {"page": JSON_PAGE, "anchor": "json.dumps"},
        ]}]}

    def run_evaluator(self):
        questions = self.directory / "questions.jsonl"
        cases = [dict(id=key, intent_group="json-comparison" if key.startswith("comparison") else key,
                      question=QUESTIONS[key], language=language, expected_status=case_type,
                      grading=self.grading(case_type))
                 for key, (language, case_type, _) in EXPECTATIONS.items()]
        questions.write_text("\n".join(map(json.dumps, cases)) + "\n", encoding="utf-8")
        output = self.directory / "run"
        argv = ["evaluate.py", str(self.index), "--questions", str(questions), "--output", str(output),
                "--strict-evidence"]
        with patch.object(sys, "argv", argv), redirect_stdout(StringIO()):
            evaluate.main()
        summary = json.loads((output / "summary.json").read_text(encoding="utf-8"))
        self.assertIs(summary["metadata"]["strict_evidence"], True)
        return {row["case"]["id"]: row for row in map(
            json.loads, (output / "results.jsonl").read_text(encoding="utf-8").splitlines()
        )}

    def run_cli(self, question):
        argv = ["rag-project", "ask", str(self.index), question, "--strict-evidence"]
        with patch.object(sys, "argv", argv), redirect_stdout(StringIO()) as stdout:
            cli.main()
        return json.loads(stdout.getvalue())

    def test_candidate_agrees_across_cli_api_and_evaluator(self):
        results = self.run_evaluator()
        with TestClient(api.app) as client:
            for key, question in QUESTIONS.items():
                with self.subTest(case=key):
                    language, _, status = EXPECTATIONS[key]
                    evaluated = results[key]
                    self.assertIsNone(evaluated["error"], evaluated)
                    self.assertEqual((evaluated["answer"]["language"], evaluated["answer"]["status"]), (language, status))
                    result = self.run_cli(question)
                    self.assertEqual(result, evaluated["answer"])
                    response = client.post("/ask", json={"question": question})
                    self.assertEqual(response.status_code, 200, response.text)
                    self.assertEqual(response.json(), {**result, "index_id": self.index_id})
                    if status == "answered":
                        self.assertIs(evaluated["checks"]["citations_ok"], True)
                        self.assertEqual({claim["chunk_id"] for claim in result["claims"]},
                                         {DUMP[0]["id"], DUMPS[0]["id"]})
                        for claim, expected in zip(result["claims"], ("fp.write() must support str input.", DUMPS_STR)):
                            self.assertIn(expected, claim["quote"])
                            row = next(row for row, _ in (DUMP, DUMPS) if row["id"] == claim["chunk_id"])
                            self.assertEqual(claim["quote"], row["source_text"][claim["start"]:claim["end"]])
                        self.assertIn("trả về" if language == "vi" else "returns", result["claims"][1]["answer"])
                    else:
                        self.assertEqual(result["claims"], [])
                        self.assertTrue(result["message"])
                        if status == "needs_clarification":
                            alternatives = ("tệp tạm", "thư mục tạm") if language == "vi" else (
                                "temporary file", "temporary directory"
                            )
                            for alternative in alternatives:
                                self.assertIn(alternative, result["message"])
                            self.assertTrue(result["message"].endswith("?"))

            response = client.post("/ask", json={"question": QUESTIONS["outside"], "strict_evidence": False})
            self.assertEqual(response.status_code, 422)
