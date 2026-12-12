"""Run the v1.0.0 dense baseline and fixed-context comparison sequentially."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import file_digest
from importlib.metadata import version
from io import BytesIO
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from urllib.request import urlopen
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[3]
FREEZE = ROOT / "evaluation/week4-freeze.json"
QUESTIONS = ROOT / "evaluation/dev.jsonl"
DEV_SHA256 = "1548e571832a4d6a700b4be0b6d2f00a26861b5f966e32f7d7f9847968e04173"
TAG = "v1.0.0"
TAG_COMMIT = "9ecf8ee7bdb287f26732099a35981c92c78cdf25"


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def verified_digest(path, expected):
    actual = digest(path)
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path}: {actual} != {expected}")
    return actual


def write_json(path, payload):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8", newline="\n")
    temporary.replace(path)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def ref(name):
    return git("rev-parse", name).decode().strip()


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def validate_oracle(cases, path, index_path, limit):
    rows = read_rows(path)
    answerable = [case for case in cases if case["expected_status"] == "answerable"]
    if [row["id"] for row in rows] != [case["id"] for case in answerable]:
        raise ValueError("Fixed contexts must cover exactly the answerable dev IDs in dev order")
    chunks = {row["id"]: row for row in read_rows(index_path / "chunks.jsonl")}
    for row in rows:
        contexts = row["contexts"]
        if (not 1 <= len(contexts) <= limit
                or len({chunk["id"] for chunk in contexts}) != len(contexts)
                or any(chunks.get(chunk["id"]) != chunk for chunk in contexts)):
            raise ValueError(f"{row['id']}: expected unique, complete rows from the frozen index")


def gather_hashes(freeze, oracle_path, oracle_sha256):
    snapshot = freeze["snapshot"]
    snapshot_dir = Path(snapshot["directory"])
    index = freeze["index"]
    expected = {
        QUESTIONS.relative_to(ROOT): DEV_SHA256,
        Path(freeze["questions"]["path"]): freeze["questions"]["sha256"],
        snapshot_dir / "source.zip": snapshot["archive_sha256"],
        snapshot_dir / "manifest.json": snapshot["manifest_sha256"],
        **{Path(index["directory"]) / name: sha for name, sha in index["sha256"].items()},
        oracle_path: oracle_sha256,
    }
    return {str(path): verified_digest(ROOT / path, sha) for path, sha in expected.items()}


def ollama_lock(endpoint, frozen, accepted_version):
    def get(path):
        with urlopen(endpoint + path, timeout=10) as stream:
            return json.load(stream)

    server_version = get("/api/version")["version"]
    model = next((row for row in get("/api/tags")["models"] if row["name"] == frozen["model"]), None)
    if not model or model["digest"] != frozen["digest"]:
        raise ValueError(f"Ollama model digest mismatch: {model}")
    if server_version != accepted_version:
        raise ValueError(f"Ollama server at {endpoint} is {server_version}; expected {accepted_version}")
    return dict(endpoint=endpoint, server_version=server_version, model=model)


def recover_top3(output, record, cases, hashes, model_before, command, note):
    results = output / "top3/results.jsonl"
    rows = read_rows(results)
    summary_path = output / "top3/summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if ([row["case"] for row in rows] != cases
            or any(row["tag_commit"] != TAG_COMMIT for row in rows)
            or summary["metadata"]["tag_commit"] != TAG_COMMIT
            or summary["latency_s"]["total"]["count"] != len(cases)
            or record["hashes_before"] != hashes or record["hashes_after"] != hashes
            or record["ollama_after"] != model_before
            or [run["mode"] for run in record["runs"]] != ["top3"]):
        raise ValueError("Cannot resume oracle: existing top3 measurement or inputs failed verification")
    top3 = record["runs"][0]
    top3.update(completed_questions=len(rows), results_sha256=digest(results),
                summary_sha256=digest(summary_path), measurement_complete=True,
                orchestrator_exit_code=1, exit_code=None,
                finished_utc=record["finished_utc"], ollama_after=record["ollama_after"])
    record["recovery"] = dict(original_manifest="execution-interrupted.json", note=note,
                              started_utc=timestamp(), command_argv=command,
                              executor_sha256=digest(Path(__file__)),
                              worker_sha256=digest(Path(__file__).with_name("worker.py")))


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--oracle", type=Path, default=Path("evaluation/v1.1/oracle-contexts.jsonl"))
    parser.add_argument("--oracle-sha256", required=True)
    parser.add_argument("--ollama-endpoint", help="Alternate localhost endpoint for a pinned portable server")
    parser.add_argument("--allow-ollama-version", help="Record and permit this specific server version deviation")
    parser.add_argument("--resume-oracle", metavar="NOTE", help="Resume after an interrupted completed top3 phase")
    args = parser.parse_args()

    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    frozen_model = freeze["ollama"]
    endpoint = (args.ollama_endpoint or frozen_model["endpoint"]).rstrip("/")
    endpoint_parts = urlsplit(endpoint)
    if (endpoint_parts.scheme != "http" or endpoint_parts.hostname not in {"127.0.0.1", "localhost", "::1"}
            or endpoint_parts.path or endpoint_parts.query or endpoint_parts.fragment or endpoint_parts.username):
        parser.error("Ollama endpoint must be a local HTTP origin")
    accepted_version = args.allow_ollama_version or frozen_model["server_version"]
    tagged_commit = ref(f"{TAG}^{{commit}}")
    if tagged_commit != TAG_COMMIT:
        raise ValueError(f"{TAG} resolves to unexpected commit {tagged_commit}")
    source_blobs = {name: ref(f"{tagged_commit}:{name}") for name in freeze["git_blobs"]}
    if source_blobs != freeze["git_blobs"] or ref(f"{tagged_commit}:evaluation/dev.jsonl") != ref_dev_blob():
        raise ValueError("Tag source or dev cases differ from the frozen inputs")

    args.oracle = (ROOT / args.oracle).resolve()
    index_path = ROOT / freeze["index"]["directory"]
    hashes = gather_hashes(freeze, args.oracle, args.oracle_sha256)
    cases = read_rows(QUESTIONS)
    counts = Counter((case["language"], case["expected_status"]) for case in cases)
    if len({case["id"] for case in cases}) != 40 or counts != {
        (language, status): expected for language in ("vi", "en")
        for status, expected in (("answerable", 12), ("ambiguous", 4), ("out_of_scope", 4))
    }:
        raise ValueError("Unexpected dev counts")
    validate_oracle(cases, args.oracle, index_path, freeze["runs"]["top_k"])

    env_settings = {**freeze["runs"]["environment"], "TRANSFORMERS_OFFLINE": "1", "PYTHONNOUSERSITE": "1",
                    "OLLAMA_URL": endpoint, "OLLAMA_MODEL": frozen_model["model"],
                    "OLLAMA_TIMEOUT": str(frozen_model["timeout_s"])}
    env = {**os.environ, **env_settings}
    env.pop("PYTHONPATH", None)
    runtime = dict(os=platform.platform(), machine=platform.machine(), node=platform.node(),
                   processor=platform.processor(), python=platform.python_version(),
                   packages={name: version(name) for name in (
                       "sentence-transformers", "faiss-cpu", "torch", "transformers", "numpy", "huggingface-hub",
                   )})
    output = (ROOT / args.output).resolve()
    if not output.is_relative_to(ROOT):
        parser.error("Output path must be inside the repository")
    model_before = ollama_lock(endpoint, frozen_model, accepted_version)
    metadata_path = output / "execution.json"
    record = dict(tag=TAG, tag_commit=tagged_commit, checkout_head=ref("HEAD"),
                  freeze_source_revision=freeze["source_revision"], frozen_source_blobs=source_blobs,
                  freeze_sha256=digest(FREEZE), executor_sha256=digest(Path(__file__)),
                  worker_sha256=digest(Path(__file__).with_name("worker.py")),
                  command_argv=[sys.executable, *sys.argv], working_directory=str(ROOT),
                  started_utc=timestamp(), hashes_before=hashes, runtime=runtime, environment=env_settings,
                  ollama_frozen=frozen_model, ollama_before=model_before,
                  ollama_version_override=args.allow_ollama_version,
                  snapshot=freeze["snapshot"], index=freeze["index"], top_k=freeze["runs"]["top_k"],
                  rerank=freeze["runs"]["rerank"], strict_evidence=frozen_model["strict_evidence"], runs=[])
    phases = [("top3", 40), ("oracle", 24)]
    if args.resume_oracle:
        interrupted = metadata_path.read_bytes()
        previous = json.loads(interrupted)
        recover_top3(output, previous, cases, hashes, model_before, record["command_argv"], args.resume_oracle)
        with (output / "execution-interrupted.json").open("xb") as stream:
            stream.write(interrupted)
        record = previous
        phases = [("oracle", 24)]
    else:
        output.mkdir(parents=True, exist_ok=False)
    write_json(metadata_path, record)
    try:
        with TemporaryDirectory(prefix="tag-", dir=output) as temporary:
            with ZipFile(BytesIO(git("archive", "--format=zip", tagged_commit, "src", "evaluation/evaluate.py"))) as archive:
                archive.extractall(temporary)
            source_hashes = {
                str(path.relative_to(temporary)): digest(path)
                for path in sorted(Path(temporary).rglob("*")) if path.is_file()
            }
            if args.resume_oracle and record["tag_files_sha256"] != source_hashes:
                raise ValueError("Extracted release files changed since top3")
            record["tag_files_sha256"] = source_hashes
            for mode, expected_count in phases:
                destination = output / mode
                command = [sys.executable, str(Path(__file__).with_name("worker.py")), mode, temporary,
                           str(QUESTIONS), str(index_path), str(args.oracle), str(destination), accepted_version]
                run = dict(mode=mode, command_argv=command, started_utc=timestamp(),
                           ollama_before=ollama_lock(endpoint, frozen_model, accepted_version))
                record["runs"].append(run)
                write_json(metadata_path, record)
                with (output / f"{mode}.log").open("w", encoding="utf-8", newline="\n") as log:
                    with subprocess.Popen(command, env=env, cwd=ROOT, stdout=subprocess.PIPE,
                                          stderr=subprocess.STDOUT, encoding="utf-8", errors="replace") as worker:
                        for line in worker.stdout:
                            log.write(line)
                            log.flush()
                            print(line, end="", flush=True)
                        run["exit_code"] = worker.wait()
                run["finished_utc"] = timestamp()
                results = destination / "results.jsonl"
                run["completed_questions"] = len(read_rows(results)) if results.exists() else 0
                if results.exists():
                    run["results_sha256"] = digest(results)
                run["ollama_after"] = ollama_lock(endpoint, frozen_model, accepted_version)
                if run["exit_code"] or run["completed_questions"] != expected_count:
                    raise RuntimeError(f"Incomplete {mode} run: {run['completed_questions']}/{expected_count}")
    finally:
        record["finished_utc"] = timestamp()
        try:
            record["hashes_after"] = gather_hashes(freeze, args.oracle, args.oracle_sha256)
            record["ollama_after"] = ollama_lock(endpoint, frozen_model, accepted_version)
        finally:
            write_json(metadata_path, record)


def ref_dev_blob():
    return git("hash-object", "--", str(QUESTIONS)).decode().strip()


if __name__ == "__main__":
    main()
