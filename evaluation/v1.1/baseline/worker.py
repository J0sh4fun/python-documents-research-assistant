"""Measure one baseline phase with the unmodified tagged ask and evaluator."""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys
from time import perf_counter

from run import FREEZE, read_rows, timestamp, write_json


class FixedSession:
    """Replace retrieval while keeping the normal ask context and answering path."""

    def __init__(self, contexts):
        self.hits = [(chunk, None) for chunk in contexts]

    def rank(self, question, *, trace=False):
        return self.hits, {"oracle": self.hits}


def evaluate_with_trace(evaluator, ask, module, case, session, tag_commit):
    calls = []
    contexts = []

    def record_transport(path, payload):
        call = dict(path=path, request=payload, response=None, error=None)
        calls.append(call)
        token = module._ollama_transport.set(None)
        try:
            call["response"] = module.ollama_request(path, payload)
            return call["response"]
        except Exception as exc:
            call["error"] = dict(type=type(exc).__name__, detail=str(exc))
            raise
        finally:
            module._ollama_transport.reset(token)

    def answer_question(question, *, on_retrieved):
        def capture(hits, rankings):
            on_retrieved(hits, rankings)
            contexts.extend(row for row, _ in hits)

        return ask(session, question, strict_evidence=False, on_retrieved=capture,
                   ollama_transport=record_transport)

    row = evaluator.evaluate_case(case, answer_question)
    row.update(contexts=contexts, model_calls=calls, tag_commit=tag_commit)
    return row


def main():
    mode, tag, questions, index, oracle, output, accepted_version = sys.argv[1:]
    started = perf_counter()
    tag = Path(tag)
    output = Path(output)
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    execution = json.loads((output.parent / "execution.json").read_text(encoding="utf-8"))
    spec = spec_from_file_location("tag_evaluate", tag / "evaluation/evaluate.py")
    evaluator = module_from_spec(spec)
    spec.loader.exec_module(evaluator)
    cases, questions_sha256 = evaluator.load_questions(Path(questions))
    sys.path.insert(0, str(tag / "src"))
    from rag_project import answer
    from rag_project.ask import ask
    from rag_project.retrieval import CONTEXT_LIMIT, RetrievalSession, encode

    if not Path(answer.__file__).resolve().is_relative_to(tag.resolve()):
        raise ValueError("Answer implementation was not imported from the extracted release tag")
    if CONTEXT_LIMIT != freeze["runs"]["top_k"] or freeze["release_retriever"] != "dense" or freeze["runs"]["rerank"]:
        raise ValueError("Tagged dense top-k configuration does not match the freeze")
    frozen_model = freeze["ollama"]
    if (answer.OLLAMA_OPTIONS != frozen_model["options"] or answer.STEP_TOKEN_LIMITS != frozen_model["step_token_limits"]
            or answer.OLLAMA_TIMEOUT != frozen_model["timeout_s"] or frozen_model["strict_evidence"]):
        raise ValueError("Tagged answer options differ from the freeze")

    session = RetrievalSession(Path(index), "dense", reranked=False)
    metadata, _, faiss_index = session.index_data
    frozen_index = freeze["index"]
    for name in ("count", "dimension", "model", "revision"):
        if metadata[name] != frozen_index[name]:
            raise ValueError(f"Index metadata differs for {name}")
    if type(faiss_index).__name__ != frozen_index["type"]:
        raise ValueError("Unexpected FAISS index type")
    encode(session.encoder, ["query: warmup"])
    retrieval_ready = perf_counter()
    model = answer.warm_answer_model()
    if model["name"] != frozen_model["model"] or model["digest"] != frozen_model["digest"]:
        raise ValueError("Answer model changed at warm-up")
    if model["server_version"] != accepted_version:
        raise ValueError("Ollama version changed at warm-up")
    answered_ready = perf_counter()

    fixed = {row["id"]: row["contexts"] for row in read_rows(Path(oracle))} if mode == "oracle" else {}
    cases = [case for case in cases if case["id"] in fixed] if mode == "oracle" else cases
    output.mkdir()
    run_metadata = dict(started_utc=timestamp(), tag_commit=execution["tag_commit"],
                        answer_model=model, mode=mode, strict_evidence=False, rerank=False,
                        context_limit=CONTEXT_LIMIT, questions_sha256=questions_sha256, corpus=metadata)
    startup = dict(encoder_and_index=retrieval_ready - started, answer_model=answered_ready - retrieval_ready,
                   total=answered_ready - started)
    write_json(output / "startup.json", {"metadata": run_metadata, "startup_s": startup})
    print(f"{mode} warm-up complete ({startup['total']:.2f} s), {len(cases)} cases", flush=True)

    records = []
    with (output / "results.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for number, case in enumerate(cases, 1):
            active_session = FixedSession(fixed[case["id"]]) if mode == "oracle" else session
            row = evaluate_with_trace(evaluator, ask, answer, case, active_session, execution["tag_commit"])
            records.append(row)
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()
            status = row["error"]["type"] if row["error"] else row["answer"]["status"]
            print(f"{number:02d}/{len(cases)} {case['id']} {status} ({row['seconds']['total']:.2f} s)", flush=True)
    summary = evaluator.summarize(records)
    summary.update(metadata=run_metadata, startup_s=startup)
    write_json(output / "summary.json", summary)
    table = evaluator.format_summary(summary)
    (output / "summary.md").write_text(table, encoding="utf-8", newline="\n")
    print(table, flush=True)


if __name__ == "__main__":
    main()
