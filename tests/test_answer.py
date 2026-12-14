from contextlib import redirect_stderr, redirect_stdout
from functools import partial
from importlib.util import find_spec
from io import StringIO
import json
import sys
import unittest
from unittest.mock import patch

if not find_spec("pydantic"):
    raise unittest.SkipTest("requires the Python Docs answer dependencies")

from rag_project.answer import CitationError, OllamaError, answer_language, generate, missing_preference, respond as ask, split_evidence
from rag_project.cli import main


respond = partial(ask, strict_evidence=True)
HITS = [({"id": "chunk-1", "name": "os.getcwd", "signature": "os.getcwd()",
          "source_text": "Return a string representing the current working directory.",
          "url": "https://docs.python.org/3.14/library/os.html#os.getcwd"}, 0.8)]


def plan(*requirements, route="answer", missing="", choices=()):
    return dict(route=route, requirements=list(requirements), missing_detail=missing, choices=list(choices))


def draft(*items):
    return dict(claims=[dict(requirement_id=f"R{i}", evidence_id=ref, answer=answer)
                        for i, (ref, answer) in enumerate(items, 1)])


def verdicts(*items, coverage="complete"):
    return dict(coverage=coverage, verdicts=[
        dict(requirement_id=f"R{i}", decision=decision, basis=basis)
        for i, (decision, basis) in enumerate(items, 1)
    ])


class AnswerTest(unittest.TestCase):
    def setUp(self):
        scorer = patch("rag_project.answer.evidence_scores", side_effect=lambda q, units: dict.fromkeys(units, 1))
        scorer.start()
        self.addCleanup(scorer.stop)

    def test_language(self):
        for question, override, expected in [
            ("How do I use os.getcwd()?", None, "en"),
            ("Xóa file?", None, "vi"),
            ("Lấy thư mục hiện tại thế nào?", None, "vi"),
            ("Which encoding handles 'tiếng Việt'?", None, "en"),
            ("What does this return?", "vi", "vi"),
            ("Làm sao đọc tệp?", "en", "en"),
            ("`os.getcwd()`", None, "vi"),
            ("os.getcwd", "en", "en"),
        ]:
            with self.subTest(question=question):
                self.assertEqual(answer_language(question, override), expected)

    def test_unknown_passage_or_evidence_id(self):
        for ref in ("S4.1", "S1.99"):
            row = dict(HITS[0][0], source_text="One. Two. Three. Four.")
            with self.subTest(ref=ref), patch("rag_project.answer.generate", side_effect=[plan("current directory"), draft((ref, "Use os.getcwd()."))]):
                with self.assertRaises(CitationError):
                    respond("os.getcwd", [(row, 1)])

    def test_exact_offsets_and_code(self):
        text = "First sentence. Another sentence.\n\n>>> x = (\n...     5)\n>>> print(x)\n5"
        units = [text[a:b] for a, b in split_evidence(text)]
        self.assertEqual(units, ["First sentence.", "Another sentence.", text[text.index(">>>"):]])

    def test_verified_claim_uses_local_metadata(self):
        replies = [plan("current directory as text"), draft(("S1.1", "os.getcwd() returns text.")),
                   verdicts(("supported", "Return a string"))]
        with patch("rag_project.answer.generate", side_effect=replies):
            result = respond("os.getcwd", HITS)
        claim = result["claims"][0]
        row = HITS[0][0]
        self.assertEqual(claim["url"], row["url"])
        self.assertEqual(claim["chunk_id"], row["id"])
        self.assertEqual(claim["quote"], row["source_text"][claim["start"]:claim["end"]])

    def test_supporting_basis_cannot_come_from_another_excerpt_or_be_invented(self):
        bytes_quote = "Return the current directory as bytes."
        other = dict(id="chunk-2", name="os.getcwdb", signature="os.getcwdb()", kind="function",
                     source_text=bytes_quote, url="https://docs.python.org/3.14/library/os.html#os.getcwdb")
        for basis in (bytes_quote, "Return the operating system's byte sequence."):
            with self.subTest(basis=basis), patch("rag_project.answer.generate", side_effect=[
                plan("Return type of os.getcwd"), draft(("S1.1", "os.getcwd() returns bytes.")),
                verdicts(("supported", basis)),
            ]) as generate_reply:
                result = respond("What does os.getcwd() return?", HITS + [(other, 0.7)])
                self.assertEqual(generate_reply.call_args.args[2]["items"][0]["evidence"]["text"],
                                 HITS[0][0]["source_text"])
                self.assertEqual((result["status"], result["claims"]), ("insufficient_information", []))

    def test_generated_claim_cannot_use_a_signature_or_heading_as_behavior_proof(self):
        signature = "csv.reader(csvfile)"
        row = dict(id="csv-reader", name="csv.reader", signature=signature, kind="function",
                   source_text=f"Examples using {signature} appear in the module overview.",
                   url="https://docs.python.org/3.14/library/csv.html#csv.reader")
        for basis in (signature, "Examples"):
            with self.subTest(basis=basis), patch("rag_project.answer.generate", side_effect=[
                plan("CSV reader output type"), draft(("S1.1", "csv.reader yields bytes.")),
                verdicts(("supported", basis)),
            ]) as generate_reply:
                result = respond("What does csv.reader yield?", [(row, 1)])
                self.assertEqual(generate_reply.call_args.args[0]["title"], "Verification")
                self.assertEqual((result["status"], result["claims"]), ("insufficient_information", []))

    def test_model_cannot_supply_its_own_quote(self):
        proposal = draft(("S1.1", "a claim"))
        proposal["claims"][0]["quote"] = "Fabricated quote."
        with patch("rag_project.answer.generate", side_effect=[plan("current directory"), proposal]):
            with self.assertRaises(OllamaError):
                respond("os.getcwd", HITS)

    def test_each_requirement_must_be_supported(self):
        other = dict(HITS[0][0], name="os.getcwdb", source_text="Return the current directory as bytes.")
        request = plan("API for working directory as text", "API for working directory as bytes")
        full_draft = draft(("S1.1", "Use os.getcwd()."), ("S2.1", "Use os.getcwdb()."))
        text_supported = ("supported", "Return a string")
        bytes_supported = ("supported", "as bytes")
        for responses, status, expected_claims in [
            ([request, full_draft, verdicts(text_supported, bytes_supported)], "answered", 2),
            ([request, full_draft, verdicts(text_supported, ("contradicted", "Different type"))],
             "insufficient_information", 0),
            ([request, full_draft, verdicts(text_supported, ("insufficient", "Unproven type"))],
             "insufficient_information", 0),
            ([request, full_draft, verdicts(text_supported, bytes_supported, coverage="incomplete")],
             "insufficient_information", 0),
            ([request, draft(("S1.1", "Use os.getcwd()."))], "insufficient_information", 0),
        ]:
            with self.subTest(status=status, responses=responses), patch("rag_project.answer.generate", side_effect=responses):
                result = respond("How do I get the current directory as text and as bytes?", HITS + [(other, 0.7)])
                self.assertEqual((result["status"], len(result["claims"])), (status, expected_claims))

    def test_real_stringio_quotes_must_prove_both_position_and_seek(self):
        inherited = "It inherits from TextIOBase."
        position = ("The stream is positioned at the start of the buffer which emulates opening an existing file "
                    "in a w+ mode, making it ready for an immediate write from the beginning or for a write that "
                    "would overwrite the initial value.")
        seek = ("To emulate opening a file in an a+ mode ready for appending, use f.seek(0, io.SEEK_END) to "
                "reposition the stream at the end of the buffer.")
        row = dict(id="stringio", name="io.StringIO", kind="class", signature="io.StringIO(initial_value='')",
                   source_text=f"A text stream using an in-memory text buffer. {inherited}\n\n{position} {seek}",
                   url="https://docs.python.org/3.14/library/io.html#io.StringIO")
        question = ('As an example, I initialized `stream = io.StringIO("text")`. Where does its cursor start, '
                    'and how do I move to the end to append?')
        request = plan("Initial stream position with initial text", "How to move to the end before appending")
        for ref, expected_quote, statement, seek_verdict, status in [
            ("S1.2", inherited, "Seek to the end of the buffer before appending.",
             ("insufficient", "No seek operation is documented"), "insufficient_information"),
            ("S1.4", seek, "Call f.seek(0, io.SEEK_END) to move to the end before appending.",
             ("supported", "use f.seek(0, io.SEEK_END)"), "answered"),
            ("S1.4", seek, "Call stream.seek(0, io.SEEK_END) to move to the end before appending.",
             ("supported", "use f.seek(0, io.SEEK_END)"), "answered"),
            ("S1.4", seek, "To append, stream.seek(0, io.SEEK_END) moves the cursor to the end.",
             ("supported", seek), "answered"),
            ("S1.4", seek, "To append without overwriting, use the `write` method with concatenated contents.",
             ("supported", seek), "insufficient_information"),
            ("S1.4", seek, "Append by writing a new string that concatenates with the existing content.",
             ("supported", seek), "insufficient_information"),
            ("S1.4", seek, "To append without overwriting, write(new_text) concatenates the existing contents.",
             ("supported", seek), "insufficient_information"),
        ]:
            proposal = draft(("S1.3", "The stream starts at the beginning of the buffer."),
                             (ref, statement))
            with self.subTest(ref=ref, statement=statement), patch("rag_project.answer.generate", side_effect=[
                request, proposal, verdicts(("supported", "positioned at the start of the buffer"), seek_verdict)
            ]) as generate_reply:
                result = respond(question, [(row, 1)])
                self.assertEqual(result["status"], status)
                items = generate_reply.call_args.args[2]["items"]
                self.assertEqual([item["evidence"]["text"] for item in items], [position, expected_quote])
                self.assertEqual([claim["quote"] for claim in result["claims"]],
                                 [position, seek] if status == "answered" else [])
                if status == "answered":
                    self.assertEqual(result["claims"][1]["answer"], statement)

    def test_fabricated_callable_is_rejected_before_verification(self):
        for statement in ("Use os.cwdbuffer().", "Use os.cwdbuffer"):
            with self.subTest(statement=statement), patch("rag_project.answer.generate", side_effect=[
                plan("working directory"), draft(("S1.1", statement))
            ]) as call:
                result = respond("What returns the current directory?", HITS)
            self.assertEqual(result["status"], "insufficient_information")
            self.assertEqual(call.call_count, 2)

    def test_planner_drops_rephrased_question_and_blocks_outside_scope(self):
        similar = plan("find current directory", route="clarify", missing="your task",
                       choices=["get the current directory", "find the current directory"])
        with patch("rag_project.answer.generate", side_effect=[similar, draft()]):
            result = respond("How do I get the current directory?", HITS)
        self.assertEqual(result["status"], "insufficient_information")
        with patch("rag_project.answer.generate", return_value=plan(route="outside")) as call:
            result = respond("Which option in numpy.load reads this file?", HITS)
        self.assertEqual(result["status"], "insufficient_information")
        call.assert_called_once()

    def test_planner_can_request_one_missing_detail_directly_in_selected_language(self):
        question = "Tệp có dấu tiếng Việt bị lỗi khi tôi đọc văn bản. Tôi nên dùng encoding nào?"
        for language, clarification in [
            ("vi", "Tệp này được lưu bằng bảng mã nào?"),
            ("en", "Which encoding was used to save the file?"),
        ]:
            with self.subTest(language=language), patch("rag_project.answer.generate", return_value=plan(
                route="clarify", missing=clarification,
            )) as generate_reply:
                result = respond(question, HITS, language)
                self.assertEqual(result, dict(status="needs_clarification", language=language,
                                              message=clarification, claims=[]))
                generate_reply.assert_called_once()

    def test_ollama_failure_includes_the_stage(self):
        with patch("rag_project.answer.generate", side_effect=[plan("working directory"), OllamaError("budget")]):
            with self.assertRaises(OllamaError) as failure:
                respond("How do I find the current directory?", HITS)
        self.assertEqual(failure.exception.step, "draft")

    def test_ollama_failures_are_execution_errors(self):
        with patch("rag_project.answer.urlopen", side_effect=ConnectionRefusedError()):
            with self.assertRaises(OllamaError):
                generate({}, "", {})
        with patch("rag_project.answer.urlopen", return_value=StringIO('{"message":{"content":"bad"}}')):
            with self.assertRaises(OllamaError):
                generate({}, "", {})

    def test_draft_with_text_but_no_source_is_insufficient_information(self):
        with patch("rag_project.answer.generate", side_effect=[
            plan("get the current directory"), draft(("", "Use os.getcwd().")),
        ]) as call:
            response = respond("What returns the current directory?", HITS)
        self.assertEqual((response["status"], response["claims"]), ("insufficient_information", []))
        self.assertEqual(call.call_count, 2)

    def test_truncated_verifier_is_insufficient_information_in_strict_mode(self):
        replies = [
            {"message": {"content": json.dumps(plan("get the current directory"))}},
            {"message": {"content": json.dumps(draft(("S1.1", "Use os.getcwd().")))}},
            {"message": {"content": '{"verdicts":[{"basis":"copy in progress'}, "done_reason": "length"},
        ]
        with patch("rag_project.answer.ollama_request", side_effect=replies) as call:
            response = respond("What returns the current directory?", HITS)
        self.assertEqual((response["status"], response["claims"]), ("insufficient_information", []))
        self.assertEqual(call.call_count, 3)

    def test_nonactionable_clarification_falls_through_to_evidence(self):
        with patch("rag_project.answer.generate", side_effect=[
            plan(route="clarify"), draft(("S1.1", "Use os.getcwd().")), verdicts(("supported", "Return a string")),
        ]) as call:
            response = respond("Which function gives the current working directory as text?", HITS)
        self.assertEqual(response["status"], "answered")
        self.assertEqual(list(call.call_args_list[1].args[2]["requirements"].values()),
                         ["Which function gives the current working directory as text?"])

    def test_all_three_passages_required_before_abstaining(self):
        with patch("rag_project.answer.generate", side_effect=[plan("current directory"), draft()]) as call:
            self.assertEqual(respond("os.getcwd", HITS * 4)["status"], "insufficient_information")
            self.assertEqual(set(call.call_args_list[1].args[2]["excerpts"]), {"S1.1", "S2.1", "S3.1"})
            self.assertEqual(call.call_count, 2)

    def test_temporary_storage_choice_changes_with_user_detail(self):
        row = dict(HITS[0][0], name="tempfile.TemporaryDirectory", signature="TemporaryDirectory()",
                   url="https://docs.python.org/3.14/library/tempfile.html#tempfile.TemporaryDirectory",
                   source_text="This class securely creates a temporary directory.")
        hits = [(row, 0.8)]
        for vague, specific, lang in [
            ("I need temporary storage. What should I create?", "I need a temporary directory.", "en"),
            ("Tôi cần chỗ tạm. Dùng gì?", "Tôi cần chỗ tạm là một thư mục chứa nhiều tệp.", "vi"),
        ]:
            with self.subTest(language=lang):
                preference = ("temporary storage type", ["temporary file", "temporary directory"])
                if lang == "vi":
                    preference = ("loại chỗ tạm", ["tệp tạm", "thư mục tạm"])
                with patch("rag_project.answer.generate", return_value=plan(
                    route="clarify", missing=preference[0], choices=preference[1]
                )) as call:
                    self.assertEqual(respond(vague, hits)["status"], "needs_clarification")
                    call.assert_called_once()
                with patch("rag_project.answer.generate", side_effect=[
                    plan("create a temporary directory"), draft(("S1.1", "tempfile.TemporaryDirectory()")),
                    verdicts(("supported", "creates a temporary directory")),
                ]):
                    clarified = respond(specific, hits)
                    self.assertEqual(clarified["status"], "answered")
                    self.assertEqual(clarified["claims"][0]["quote"], row["source_text"])

    def test_version_history_is_not_candidate_for_runtime_behavior(self):
        row = dict(HITS[0][0], source_text="Changed in version 3.10: Added the dir_fd parameter.\n\n"
                                           "Return an iterator without storing all matches.")
        with patch("rag_project.answer.generate", side_effect=[plan("find an iterator"), draft()]) as call:
            respond("How can I iterate over matches?", [(row, 1)])
        self.assertEqual(set(call.call_args_list[1].args[2]["excerpts"]), {"S1.2"})

    def test_release_directory_definition_keeps_the_documented_api_name(self):
        cases = [
            ("I need a temporary directory for multiple files.", "tempfile.TemporaryDirectory", "class",
             "This class securely creates a temporary directory."),
            ("Làm sao lấy thư mục làm việc hiện tại dưới dạng đối tượng Path?", "pathlib.Path.cwd", "method",
             "Return a new path object representing the current directory."),
        ]
        for question, api, kind, definition in cases:
            row = dict(HITS[0][0], name=api, kind=kind, source_text=definition)
            with self.subTest(api=api), patch("rag_project.answer.generate") as generate_reply:
                result = ask(question, [(row, 0.8)])
                generate_reply.assert_not_called()
                self.assertEqual(result["status"], "answered")
                self.assertIn(f"{api}()", result["claims"][0]["answer"])
                self.assertEqual(result["claims"][0]["quote"], definition)

    def test_release_module_function_request_excludes_implementation_overview(self):
        overview = dict(HITS[0][0], name="glob overview", kind="section",
                        source_text="This is implemented with os.scandir() and fnmatch.fnmatch().")
        function = dict(HITS[0][0], name="glob.iglob", kind="function",
                        source_text="Return an iterator over matches.")
        with patch("rag_project.answer.generate", return_value=dict(evidence_ids=[], clarification_options=[])) as call:
            ask("Which glob function yields matches lazily?", [(overview, 1), (function, 0.8)])
        self.assertEqual(set(call.call_args.args[2]["excerpts"]), {"S2.1"})

        function["source_text"] = "Return an iterator over matches without actually storing them all simultaneously."
        with patch("rag_project.answer.generate") as call:
            reply = ask("Which glob function yields matches lazily without storing them?", [(function, 1)])
        call.assert_not_called()
        self.assertEqual(reply["claims"][0]["quote"], function["source_text"])

    def test_iterator_lookup_needs_evidence_for_an_additional_argument(self):
        row = dict(HITS[0][0], name="glob.iglob", kind="function", signature="glob.iglob(pathname, *, recursive=False)",
                   url="https://docs.python.org/3.14/library/glob.html#glob.iglob",
                   source_text="Return an iterator over matches without actually storing them all simultaneously.")
        question = ("Which glob function yields matches lazily without storing them and accepts an option "
                    "to control case sensitivity?")

        def generate_reply(schema, instructions, data, *, token_limit):
            if schema["title"] == "Verification":
                self.assertEqual(data["question"], question)
                self.assertEqual(data["items"][0]["requirement"], question)
                return verdicts(("insufficient", "Missing argument for case sensitivity"), coverage="incomplete")
            if schema["title"] == "QuestionPlan":
                return plan("Find a lazy iterator over matches", "Find the argument for controlling case sensitivity")
            self.assertEqual(schema["title"], "Draft")
            return draft(("S1.1", "Use glob.iglob() for lazy iteration without storing all matches."))

        with patch("rag_project.answer.generate", side_effect=generate_reply):
            self.assertEqual(respond(question, [(row, 1)])["status"], "insufficient_information")

    def test_direct_iterator_lookup_returns_its_matched_behavior_quote(self):
        signature = "glob.iglob(pathname, *, recursive=False)"
        quote = "Return an iterator over matches without actually storing them all simultaneously."
        row = dict(id="glob-iglob", name="glob.iglob", kind="function", signature=signature, source_text=quote,
                   url="https://docs.python.org/3.14/library/glob.html#glob.iglob")
        with patch("rag_project.answer.generate") as generate_reply:
            result = respond("Which glob function yields matches lazily without storing them?", [(row, 1)])
        generate_reply.assert_not_called()
        self.assertEqual(result["status"], "answered")
        claim, = result["claims"]
        self.assertIn("glob.iglob()", claim["answer"])
        self.assertEqual((claim["quote"], claim["start"], claim["end"]), (quote, 0, len(quote)))

    def test_source_contract_includes_each_state_and_trigger_or_encoding(self):
        json_encoding_text = ("Changed in version 3.6: s can now be of type bytes or bytearray. "
                              "The input encoding should be UTF-8, UTF-16 or UTF-32.")
        samples = [
            (
                "tempfile.SpooledTemporaryFile",
                "This class operates exactly as TemporaryFile() does, except that data is spooled in memory until "
                "the file size exceeds max_size, or until the file’s fileno() method is called, at which point "
                "the contents are written to disk and operation proceeds as with TemporaryFile().",
                "With SpooledTemporaryFile, what happens when I reach max_size or call fileno() first?",
                ("starts in memory", "exceeds max_size", "fileno()", "disk"),
            ),
            (
                "json.loads",
                json_encoding_text,
                "Với đầu vào bytearray, json.loads chấp nhận mã hóa nào?",
                ("chấp nhận", "UTF-8", "UTF-16", "UTF-32"),
            ),
            (
                "json.loads",
                json_encoding_text,
                "Which encodings can json.loads accept when I pass a bytearray containing a JSON document?",
                ("accepts", "UTF-8", "UTF-16", "UTF-32"),
            ),
        ]
        for name, text, question, expected_parts in samples:
            source = dict(HITS[0][0], name=name, source_text=text)
            with self.subTest(question=question), patch("rag_project.answer.generate") as model:
                response = respond(question, [(source, 1)])
                self.assertEqual(response["status"], "answered")
                claim, = response["claims"]
                for fragment in expected_parts:
                    self.assertIn(fragment, claim["answer"])
                self.assertEqual(claim["quote"], text[claim["start"]:claim["end"]])
                model.assert_not_called()

    def test_source_contract_delegates_an_additional_requested_operation(self):
        quote = ("This class operates exactly as TemporaryFile() does, except that data is spooled in memory until "
                 "the file size exceeds max_size, or until the file’s fileno() method is called, at which point "
                 "the contents are written to disk and operation proceeds as with TemporaryFile().")
        source = dict(HITS[0][0], name="tempfile.SpooledTemporaryFile", source_text=quote)
        question = ("What happens in SpooledTemporaryFile if I exceed max_size or call fileno() early "
                    "and should I use it as a context manager?")
        with patch("rag_project.answer.generate", side_effect=[plan("rollover", "context manager"), draft()]) as model:
            response = respond(question, [(source, 1)])
        self.assertEqual(response["status"], "insufficient_information")
        self.assertEqual(model.call_count, 2)

    def test_json_loads_follow_on_description_requires_evidence_for_both_parts(self):
        encodings = "The input encoding should be UTF-8, UTF-16 or UTF-32."
        invalid_json = "JSONDecodeError – When the data being deserialized is not a valid JSON document."
        page = "https://docs.python.org/3.14/library/json.html"
        loads = dict(id="loads", name="json.loads", kind="function", signature="json.loads(s)",
                     url=f"{page}#json.loads", source_text=(
                         "Identical to load(), but instead of a file-like object, deserialize s "
                         "(a str, bytes or bytearray instance containing a JSON document) to a Python object "
                         "using this conversion table.\n\n"
                         "Changed in version 3.6: s can now be of type bytes or bytearray. " + encodings
                     ))
        load = dict(id="load", name="json.load", kind="function", signature="json.load(fp)",
                    url=f"{page}#json.load", source_text=invalid_json)
        variants = [
            ("en", "Which encodings does json.loads accept for bytearray input? Describe how invalid JSON is handled.",
             "json.loads accepts UTF-8, UTF-16 and UTF-32 for bytearray input.", "Invalid JSON raises JSONDecodeError."),
            ("en", "List the encodings json.loads accepts for bytearray input. Describe how invalid JSON is handled.",
             "json.loads accepts UTF-8, UTF-16 and UTF-32 for bytearray input.", "Invalid JSON raises JSONDecodeError."),
            ("vi", "json.loads chấp nhận mã hóa nào cho bytearray? Mô tả cách xử lý JSON không hợp lệ.",
             "json.loads chấp nhận UTF-8, UTF-16 và UTF-32 cho bytearray.", "JSON không hợp lệ gây ra JSONDecodeError."),
            ("vi", "json.loads chấp nhận mã hóa nào cho bytearray? JSON không hợp lệ được xử lý ra sao?",
             "json.loads chấp nhận UTF-8, UTF-16 và UTF-32 cho bytearray.", "JSON không hợp lệ gây ra JSONDecodeError."),
        ]
        for language, question, encoding_answer, error_answer in variants:
            for has_error_evidence in (True, False):
                hits = [(loads, 1), (load, 0.9)] if has_error_evidence else [(loads, 1)]
                request = plan("Accepted encodings for bytearray", "Handling invalid JSON")
                if has_error_evidence:
                    replies = [request, draft(("S1.3", encoding_answer), ("S2.1", error_answer)),
                               verdicts(("supported", "UTF-8, UTF-16 or UTF-32"), ("supported", "JSONDecodeError – When"))]
                    stages = ["QuestionPlan", "Draft", "Verification"]
                else:
                    replies = [request, draft(("S1.3", encoding_answer), ("", ""))]
                    stages = ["QuestionPlan", "Draft"]
                with self.subTest(language=language, has_error_evidence=has_error_evidence), \
                        patch("rag_project.answer.generate", side_effect=replies) as model:
                    response = respond(question, hits)
                    self.assertEqual([call.args[0]["title"] for call in model.call_args_list], stages)
                    self.assertTrue(all(call.args[2]["question"] == question for call in model.call_args_list))
                    self.assertEqual(response["language"], language)
                    if has_error_evidence:
                        self.assertEqual(response["status"], "answered")
                        self.assertEqual([claim["answer"] for claim in response["claims"]], [encoding_answer, error_answer])
                        for claim, source, quote in zip(response["claims"], (loads, load), (encodings, invalid_json)):
                            self.assertEqual((claim["chunk_id"], claim["url"]), (source["id"], source["url"]))
                            self.assertEqual(claim["quote"], quote)
                            self.assertEqual(claim["quote"], source["source_text"][claim["start"]:claim["end"]])
                    else:
                        self.assertEqual((response["status"], response["claims"]), ("insufficient_information", []))

    def test_clarify_only_unspecified_formatting_goal(self):
        passages = [{"name": "--indent", "text": "Mutually exclusive options for whitespace control."}]
        question = "Which setting changes JSON formatting?"
        self.assertIn("indentation", missing_preference(question, passages, "en"))
        self.assertIn("indentation", missing_preference(question, [], "en", expanded=True))
        self.assertEqual(missing_preference("Which setting changes JSON formatting to two spaces?", passages, "en"), "")

    def test_link_choice_respects_specified_target_and_language(self):
        passages = [{"text": "follow_symlinks controls whether the target is copied."}]
        general = "Which follow_symlinks value should I use to copy this link"
        self.assertIn("nội dung", missing_preference(general + "?", passages, "vi"))
        self.assertEqual(missing_preference(general + "'s target?", passages, "vi"), "")

    def test_followup_requests_the_missing_observation(self):
        for vague, concrete, language in [
            ("My CSV reads wrong. Which setting should I change?",
             "My CSV reads wrong because the delimiter is semicolon. Which setting should I change?", "en"),
            ("Tôi cần sửa đường dẫn trước khi hiển thị. Dùng gì?",
             "Tôi cần đường dẫn tuyệt đối trước khi hiển thị. Dùng gì?", "vi"),
        ]:
            with self.subTest(language=language):
                self.assertTrue(missing_preference(vague, [], language))
                self.assertFalse(missing_preference(concrete, [], language))

    @unittest.skipUnless(find_spec("faiss") and find_spec("sentence_transformers"), "requires retrieval dependencies")
    def test_cli_errors_are_distinct_from_abstention(self):
        argv = ["rag-project", "ask", "unused-index", "How do I use this?", "--strict-evidence"]
        with patch.object(sys, "argv", argv), patch("rag_project.retrieval.RetrievalSession") as session:
            session.return_value.rank.return_value = (HITS, {"dense": HITS})
            for failure, code, label in [(OllamaError("connection refused"), 3, "ollama_error"),
                                         (CitationError("unknown source"), 4, "citation_error")]:
                with patch("rag_project.answer.generate", side_effect=failure), redirect_stderr(StringIO()) as err:
                    with self.assertRaises(SystemExit) as caught:
                        main()
                    self.assertEqual(caught.exception.code, code)
                    self.assertEqual(json.loads(err.getvalue())["error"], label)
            with patch("rag_project.answer.generate", return_value=plan(route="outside")), redirect_stdout(StringIO()) as out:
                main()
            self.assertEqual(json.loads(out.getvalue())["status"], "insufficient_information")

    @unittest.skipUnless(find_spec("faiss") and find_spec("sentence_transformers"), "requires retrieval dependencies")
    def test_cli_hybrid_sends_three_passages_and_keeps_json_stdout(self):
        hits = [(dict(HITS[0][0], id=f"chunk-{i}"), 1 / i) for i in range(1, 5)]
        trace = {"dense": hits, "bm25": hits[::-1], "rrf": hits}
        argv = ["rag-project", "ask", "unused-index", "os.getcwd", "--retriever", "hybrid", "--show-ranks"]
        with patch.object(sys, "argv", argv), \
                patch("rag_project.retrieval.RetrievalSession") as session, \
                patch("rag_project.answer.respond", return_value={"status": "answered"}) as answer, \
                redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()) as err:
            session.return_value.rank.return_value = (hits, trace)
            main()
        self.assertEqual(answer.call_args.args[1], hits[:3])
        self.assertEqual(json.loads(out.getvalue()), {"status": "answered"})
        self.assertIn("bm25: 4 passages", err.getvalue())
        self.assertIn("rrf: 4 passages", err.getvalue())
