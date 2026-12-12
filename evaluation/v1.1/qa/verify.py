"""Independently verify baseline input identity, result traces, and latency."""

import argparse
from collections import Counter
from datetime import datetime
import hashlib
from io import BytesIO
import json
import math
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urldefrag
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[3]
FREEZE = ROOT / "evaluation/week4-freeze.json"
DEV = ROOT / "evaluation/dev.jsonl"
ORACLE = ROOT / "evaluation/v1.1/oracle-contexts.jsonl"
RELEASE = "9ecf8ee7bdb287f26732099a35981c92c78cdf25"


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def read_json(path):
    return json.loads(path.read_bytes())


def read_jsonl(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def hash_file(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def git(*arguments):
    return subprocess.check_output(["git", *arguments], cwd=ROOT)


def verify_frozen_inputs():
    frozen = read_json(FREEZE)
    revision = git("rev-parse", "v1.0.0^{commit}").decode().strip()
    require(revision == RELEASE, "Unexpected v1.0.0 tag revision")
    for name, expected_blob in frozen["git_blobs"].items():
        blob = git("rev-parse", f"{revision}:{name}").decode().strip()
        require(blob == expected_blob, f"Release blob mismatch: {name}")
    require(git("show", f"{revision}:evaluation/dev.jsonl") == DEV.read_bytes(),
            "Dev question bytes differ from tag")
    previous = frozen["questions"]
    require(hash_file(ROOT / previous["path"]) == previous["sha256"],
            "Prior holdout differs from freeze")
    snapshot = frozen["snapshot"]
    snapshot_dir = ROOT / snapshot["directory"]
    for name, fingerprint in (("source.zip", "archive_sha256"), ("manifest.json", "manifest_sha256")):
        require(hash_file(snapshot_dir / name) == snapshot[fingerprint], f"Snapshot mismatch: {name}")
    manifest = read_json(snapshot_dir / "manifest.json")
    require(manifest["python_version"] == snapshot["python_version"]
            and set(manifest["modules"]) == set(snapshot["modules"]), "Unexpected snapshot version or corpus")
    with ZipFile(snapshot_dir / "source.zip") as archive:
        archive_paths = archive.namelist()
        for relative in manifest["modules"].values():
            members = [name for name in archive_paths if name == relative or name.endswith(f"/{relative}")]
            require(len(members) == 1 and archive.read(members[0]) == (snapshot_dir / relative).read_bytes(),
                    f"Extracted snapshot page differs from frozen ZIP: {relative}")
    index = frozen["index"]
    index_dir = ROOT / index["directory"]
    for name, expected_digest in index["sha256"].items():
        require(hash_file(index_dir / name) == expected_digest, f"Index mismatch: {name}")
    rows = read_jsonl(index_dir / "chunks.jsonl")
    indexed = {row["id"]: row for row in rows}
    require(len(rows) == len(indexed) == index["count"], "Frozen chunk count or duplicate mismatch")
    return frozen, indexed


def answer_evidence(answer, contexts):
    claims = answer["claims"]
    require(bool(claims) == (answer["status"] == "answered"), "Answer status and claims disagree")
    for claim in claims:
        ref_match = re.fullmatch(r"S([1-9][0-9]*)\.([1-9][0-9]*)", claim["evidence_id"])
        require(ref_match is not None, "Invalid evidence ID")
        source_id = f"S{ref_match[1]}"
        index = int(ref_match[1]) - 1
        require(index < len(contexts) and claim["source_id"] == source_id, "Unknown claim source")
        source = contexts[index]
        require((claim["chunk_id"], claim["url"]) == (source["id"], source["url"]),
                "Claim chunk identity does not match source")
        text = source["source_text"]
        start, end = claim["start"], claim["end"]
        require(type(start) is int and type(end) is int and 0 <= start < end <= len(text),
                "Claim offset outside context")
        require(claim["quote"].strip() and text[start:end] == claim["quote"],
                "Claim quote differs from exact source slice")


def verify_excerpt(excerpt, source):
    require(set(excerpt) == {"api", "signature", "text"}, "Unexpected information in source excerpt")
    require((excerpt["api"], excerpt["signature"]) == (source["name"], source["signature"]),
            "Excerpt heading differs from input context")
    require(excerpt["text"].strip() and excerpt["text"] in source["source_text"],
            "Excerpt differs from input context")


def model_trace(calls, question, contexts, model):
    excerpts = None
    selected_ids = []
    written = None
    for call in calls:
        require(call["path"] == "/api/chat", "Unexpected per-question Ollama endpoint")
        request = call["request"]
        require(request["model"] == model["model"] and request["options"] == model["options"]
                and request["stream"] is False, "Unexpected Ollama request configuration")
        messages = request["messages"]
        require([item["role"] for item in messages] == ["system", "user"], "Unexpected Ollama message sequence")
        data = json.loads(messages[1]["content"])
        require(data["question"] == question, "Ollama question differs from frozen dev")
        keys = set(data)
        if keys == {"question", "excerpts"}:
            require(excerpts is None, "Unexpected second selection call")
            excerpts = data["excerpts"]
            for evidence_id, excerpt in excerpts.items():
                match = re.fullmatch(r"S([1-9][0-9]*)\.[1-9][0-9]*", evidence_id)
                require(match is not None and int(match[1]) <= len(contexts), "Excerpt source outside context")
                verify_excerpt(excerpt, contexts[int(match[1]) - 1])
            if call["response"]:
                try:
                    selection = json.loads(call["response"]["message"]["content"])
                    if isinstance(selection.get("evidence_ids"), list):
                        selected_ids = [ref for ref in selection["evidence_ids"] if isinstance(ref, str)]
                except (AttributeError, KeyError, TypeError, ValueError):
                    pass  # Preserve malformed model responses as recorded execution failures.
        elif keys == {"question", "documentation"}:
            require(excerpts is not None and data["documentation"] in
                    (excerpts[ref] for ref in selected_ids if ref in excerpts),
                    "Writing received excerpt not selected by model")
            written = data["documentation"]
        elif keys == {"question", "claim", "evidence"}:
            require(written is not None and data["evidence"] == written,
                    "Checking received excerpt different from writing")
        else:
            raise ValueError(f"Unexpected Ollama prompt fields: {sorted(keys)}")
    return None if excerpts is None else {ref: excerpts[ref] for ref in selected_ids if ref in excerpts}


def verify_oracle(rows, cases, index):
    answerable = [case for case in cases if case["expected_status"] == "answerable"]
    require(len(rows) == len(answerable) == 24, "Unexpected oracle row count")
    locked = {}
    for row, case in zip(rows, answerable, strict=True):
        case_id = case["id"]
        require(row["id"] == case_id, f"{case_id}: oracle ID or order differs from dev")
        contexts = row["contexts"]
        chunks = {chunk["id"]: chunk for chunk in contexts}
        require(1 <= len(contexts) == len(chunks) <= 3, f"{case_id}: oracle context count")
        require(all(index.get(chunk_id) == chunk for chunk_id, chunk in chunks.items()),
                f"{case_id}: oracle context differs from frozen chunk")
        points = set()
        anchors = set()
        evidence_ids = set()
        for evidence in row["evidence"]:
            chunk = chunks[evidence["chunk_id"]]
            page, fragment = urldefrag(chunk["url"])
            anchor = unquote(fragment)
            require((page, anchor) == (evidence["page"], evidence["anchor"]),
                    f"{case_id}: oracle evidence anchor differs from chunk")
            require(evidence["verbatim_excerpts"]
                    and all(excerpt and excerpt in chunk["source_text"] for excerpt in evidence["verbatim_excerpts"]),
                    f"{case_id}: missing oracle evidence excerpt")
            points.update(evidence["required_point_numbers"])
            anchors.add((page, anchor))
            evidence_ids.add(chunk["id"])
        grading = case["grading"]
        number = row["accepted_alternative_number"]
        routes = grading["evidence_any_of"]
        require(type(number) is int and 1 <= number <= len(routes), f"{case_id}: invalid route number")
        route = {(source["page"], source["anchor"]) for source in routes[number - 1]["all_of"]}
        require(anchors == route and evidence_ids == set(chunks), f"{case_id}: oracle route mismatch")
        require(points == set(range(1, len(grading["required_points"]) + 1)),
                f"{case_id}: oracle missing required points")
        locked[case_id] = contexts
    return locked


def verify_row(row, case, indexed, expected_contexts, model):
    require(row["case"] == case, "Row differs from frozen dev case")
    contexts = row["contexts"]
    require(len(contexts) <= 3 and len({chunk["id"] for chunk in contexts}) == len(contexts),
            "Context count or duplicate mismatch")
    if expected_contexts is not None:
        require(contexts == expected_contexts, "Oracle context content or ordering differs from lock")
    for chunk in contexts:
        require(indexed.get(chunk["id"]) == chunk, "Context bytes differ from frozen index chunk")
    observed = [(hit["rank"], hit["chunk_id"], hit["url"], hit["name"], hit["text"]) for hit in row["retrieved"]]
    expected = [(rank, chunk["id"], chunk["url"], chunk["name"], chunk["source_text"])
                for rank, chunk in enumerate(contexts, 1)]
    require(observed == expected, "Retrieval trace differs from supplied contexts")
    if row["error"] is None:
        require(row["answer"] is not None and (expected_contexts is not None or len(contexts) == 3),
                "Successful run lacks answer or all three top hits")
    selected = model_trace(row["model_calls"], case["question"], contexts, model)
    if row["answer"] is not None:
        answer_evidence(row["answer"], contexts)
        if selected is not None:
            for claim in row["answer"]["claims"]:
                require(selected.get(claim["evidence_id"], {}).get("text") == claim["quote"],
                        "Final quote did not match selected evidence")
    total = row["seconds"]["total"]
    require(type(total) in (int, float) and math.isfinite(total) and total >= 0,
            "Invalid total latency")


def latency(values):
    ordered = sorted(values)
    size = len(ordered)
    return {"count": size, "p95": ordered[math.ceil(0.95 * size) - 1] if size else None}


def verify_results(run_dir, cases, oracle, index, model):
    report = {}
    for mode, eligible in (("top3", cases), ("oracle", [
        case for case in cases if case["expected_status"] == "answerable"
    ])):
        results_file = run_dir / mode / "results.jsonl"
        rows = read_jsonl(results_file)
        require(len(rows) == len(eligible), f"{mode}: expected {len(eligible)} rows, found {len(rows)}")
        for row, case in zip(rows, eligible, strict=True):
            try:
                require(row["tag_commit"] == RELEASE, "Result revision differs from tag")
                context = oracle[case["id"]] if mode == "oracle" else None
                verify_row(row, case, index, context, model)
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"{mode}/{case['id']}: {exc}") from exc
        report[mode] = {
            "rows": len(rows),
            "sha256": hash_file(results_file),
            "errors_by_stage": Counter(row["error"]["stage"] for row in rows if row["error"]),
            "total_seconds_all_attempts": latency([row["seconds"]["total"] for row in rows]),
            "total_seconds_successes": latency([row["seconds"]["total"] for row in rows if not row["error"]]),
        }
    return report


def verify_harness(execution, run_dir):
    current = ROOT / "evaluation/v1.1/baseline"
    recovery = execution.get("recovery")
    copies = [(execution, current)]
    if recovery:
        require(recovery["original_manifest"] == "execution-interrupted.json", "Unknown recovery manifest")
        original = read_json(run_dir / "execution-interrupted.json")
        original_phase, = original["runs"]
        top3 = execution["runs"][0]
        require(all(top3[key] == original_phase[key] for key in ("mode", "command_argv", "started_utc", "ollama_before"))
                and top3["finished_utc"] == original["finished_utc"]
                and top3["ollama_after"] == original["ollama_after"]
                and execution["hashes_before"] == original["hashes_before"] == original["hashes_after"]
                and execution["tag_files_sha256"] == original["tag_files_sha256"],
                "Recovery disagrees with original measured run")
        copies = [(original, run_dir / "top3-executor"), (recovery, current)]
        require((execution["executor_sha256"], execution["worker_sha256"])
                == (original["executor_sha256"], original["worker_sha256"]), "Original source fingerprint changed")
        require(original["worker_sha256"] == recovery["worker_sha256"],
                "Measurement worker changed between stages")
        require(datetime.fromisoformat(top3["finished_utc"]) <= datetime.fromisoformat(recovery["started_utc"])
                <= datetime.fromisoformat(execution["runs"][1]["started_utc"]), "Invalid recovery chronology")
    for record, directory in copies:
        for field, name in (("executor_sha256", "run.py"), ("worker_sha256", "worker.py")):
            require(record[field] == hash_file(directory / name), f"Harness differs from recorded {name}")


def verify_execution(run_dir, frozen, report):
    execution = read_json(run_dir / "execution.json")
    model = frozen["ollama"]
    require((execution["tag"], execution["tag_commit"], execution["freeze_source_revision"])
            == ("v1.0.0", RELEASE, frozen["source_revision"]), "Execution provenance mismatch")
    require(execution["frozen_source_blobs"] == frozen["git_blobs"]
            and execution["freeze_sha256"] == hash_file(FREEZE), "Execution freeze fingerprints differ")
    require(execution["hashes_before"] == execution["hashes_after"], "Input fingerprint changed during run")
    for path, digest in execution["hashes_before"].items():
        require(hash_file(ROOT / path) == digest, f"Execution input fingerprint mismatch: {Path(path).name}")
    tag_archive = git("archive", "--format=zip", RELEASE, "src", "evaluation/evaluate.py")
    with ZipFile(BytesIO(tag_archive)) as archive:
        entries = {entry.filename: hashlib.sha256(archive.read(entry)).hexdigest()
                   for entry in archive.infolist() if not entry.is_dir()}
    recorded = {name.replace("\\", "/"): digest for name, digest in execution["tag_files_sha256"].items()}
    require(recorded == entries, "Executed source differs from independently exported tag archive")
    require(all(recorded[name] == digest for name, digest in frozen["worktree_sha256"].items()),
            "Exported tag source differs from frozen worktree bytes")
    verify_harness(execution, run_dir)
    endpoint = execution["ollama_before"]["endpoint"]
    require(execution["ollama_frozen"] == model and execution["ollama_version_override"] is None,
            "Unexpected Ollama version override or model configuration change")
    require(all(execution["environment"].get(key) == value for key, value in frozen["runs"]["environment"].items()),
            "Environment differs from freeze")
    require(execution["top_k"] == 3 and execution["rerank"] is False and execution["strict_evidence"] is False,
            "Incorrect run flags")
    phases = execution["runs"]
    require([phase["mode"] for phase in phases] == ["top3", "oracle"], "Unexpected run order")
    for record in [execution, *phases]:
        for key in ("ollama_before", "ollama_after"):
            observed = record[key]
            require((observed["endpoint"], observed["server_version"], observed["model"]["name"],
                     observed["model"]["digest"]) == (endpoint, model["server_version"], model["model"], model["digest"]),
                    "Run did not stick to one Ollama endpoint, version and model digest")
    previous_finish = datetime.fromisoformat(execution["started_utc"])
    for phase in phases:
        mode = phase["mode"]
        started = datetime.fromisoformat(phase["started_utc"])
        finished = datetime.fromisoformat(phase["finished_utc"])
        startup = read_json(run_dir / mode / "startup.json")
        metadata = startup["metadata"]
        warmed = datetime.fromisoformat(metadata["started_utc"])
        require(previous_finish <= started <= warmed <= finished, f"{mode}: timings overlap or precede warm-up")
        previous_finish = finished
        if mode == "top3" and execution.get("recovery"):
            log = (run_dir / "top3.log").read_text(encoding="utf-8")
            require(phase["exit_code"] is None and phase["orchestrator_exit_code"] == 1
                    and phase["measurement_complete"] is True and "40/40 dev-040 " in log
                    and phase["summary_sha256"] == hash_file(run_dir / "top3/summary.json"),
                    "Top3 recovery lacks completion evidence")
            report[mode]["orchestrator_exit_code"] = 1
        else:
            require(phase["exit_code"] == 0, f"{mode}: worker failed")
        require(phase["completed_questions"] == report[mode]["rows"]
                and phase["results_sha256"] == report[mode]["sha256"], f"{mode}: result manifest mismatch")
        require(metadata["tag_commit"] == RELEASE and metadata["questions_sha256"] == report["dev_sha256"]
                and metadata["context_limit"] == 3 and metadata["mode"] == mode
                and metadata["strict_evidence"] is False and metadata["rerank"] is False,
                f"{mode}: worker metadata mismatch")
        warmed_model = metadata["answer_model"]
        for key in ("digest", "server_version", "options", "step_token_limits", "timeout_s"):
            require(warmed_model[key] == model[key], f"{mode}: warm-up model mismatch: {key}")
        require(warmed_model["name"] == model["model"] and all(value > 0 for value in startup["startup_s"].values()),
                f"{mode}: missing warm-up evidence")
        summary = read_json(run_dir / mode / "summary.json")
        nearest_rank = report[mode]["total_seconds_all_attempts"]
        require(all(summary["latency_s"]["total"][key] == value for key, value in nearest_rank.items()),
                f"{mode}: nearest-rank p95 differs from summary")
        report[mode]["warmup_seconds"] = startup["startup_s"]["total"]
    report["ollama"] = {"endpoint": endpoint, "server_version": model["server_version"], "digest": model["digest"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path, nargs="?")
    args = parser.parse_args()
    frozen, index = verify_frozen_inputs()
    cases = read_jsonl(DEV)
    require(len(cases) == len({case["id"] for case in cases}) == 40, "Unexpected dev count")
    report = {"release_revision": RELEASE, "dev_sha256": hash_file(DEV), "chunk_count": len(index)}
    oracle = verify_oracle(read_jsonl(ORACLE), cases, index)
    report.update(oracle_cases=len(oracle), oracle_sha256=hash_file(ORACLE))
    if args.run_dir:
        report.update(verify_results(args.run_dir, cases, oracle, index, frozen["ollama"]))
        verify_execution(args.run_dir, frozen, report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
