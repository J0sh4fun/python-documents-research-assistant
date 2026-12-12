"""Verify the sealed v1.1 acceptance set offline without displaying its contents."""

import argparse
from collections import Counter, defaultdict
from hashlib import file_digest
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unicodedata
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[3]
BUNDLE = ROOT / "data/python-docs/evaluation/v1.1-holdout"
FREEZE = ROOT / "evaluation/week4-freeze.json"
EXPECTED = {"answerable": 18, "ambiguous": 6, "out_of_scope": 6}
RUBRIC_FIELDS = {
    "answerable": {"required_points", "evidence_any_of"},
    "ambiguous": {"clarify"},
    "out_of_scope": {"scope_reason"},
}
ROW_FIELDS = {"id", "question", "language", "expected_status", "intent_group", "grading"}
DOCS = "https://docs.python.org/3.14"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_rows(path):
    raw = path.read_bytes()
    require(raw.endswith(b"\n") and b"\r" not in raw, f"{path.name}: expected UTF-8 LF JSONL")
    for number, line in enumerate(raw.decode("utf-8").split("\n")[:-1], 1):
        try:
            row = json.loads(line)
        except json.JSONDecodeError as error:
            raise ValueError(f"{path.name}: malformed JSON on line {number}") from error
        require(isinstance(row, dict), f"{path.name}: line {number} is not a JSON object")
        yield row


def words(text):
    return tuple(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).casefold()))


def nonempty(text):
    return isinstance(text, str) and bool(text.strip())


class PageAnchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        self.ids.update(value for name, value in attrs if name == "id" and value)


def verify_snapshot(freeze):
    spec = freeze["snapshot"]
    directory = ROOT / spec["directory"]
    manifest_path = directory / "manifest.json"
    require(digest(manifest_path) == spec["manifest_sha256"], "Snapshot manifest hash differs")
    manifest = read_json(manifest_path)
    require(manifest["python_version"] == spec["python_version"] == "3.14.10", "Wrong Python snapshot")
    require(
        set(manifest["modules"]) == set(spec["modules"]) and directory.name == spec["id"],
        "Snapshot layout differs from the freeze",
    )
    archive = directory / manifest["archive"]
    require(digest(archive) == manifest["sha256"] == spec["archive_sha256"], "Snapshot ZIP hash differs")
    sources = {}
    with ZipFile(archive) as bundle:
        for module, relative in manifest["modules"].items():
            members = [name for name in bundle.namelist() if name == relative or name.endswith("/" + relative)]
            raw = (directory / relative).read_bytes()
            require(len(members) == 1 and bundle.read(members[0]) == raw, f"Snapshot page differs for {module}")
            page = PageAnchors()
            page.feed(raw.decode("utf-8"))
            page.close()
            sources[f"{DOCS}/{relative}"] = (module, page.ids)
    return sources


def verify_prior_inputs(manifest, freeze):
    ids, questions, intents = set(), set(), set()
    require(set(manifest["prior_sha256"]) == {"dev.jsonl", "test.jsonl"}, "Prior input manifest differs")
    require(manifest["prior_sha256"]["test.jsonl"] == freeze["questions"]["sha256"], "Prior test hash differs")
    for filename, expected in manifest["prior_sha256"].items():
        path = ROOT / "evaluation" / filename
        require(digest(path) == expected, f"{filename}: prior input hash differs")
        rows = list(read_rows(path))
        require(len(rows) == 40, f"{filename}: expected 40 prior rows")
        for row in rows:
            ids.add(row["id"])
            questions.add(words(row["question"]))
            intents.add(words(row["intent_group"]))
    return ids, questions, intents


def verify_evidence(grade, sources, label):
    points = grade["required_points"]
    routes = grade["evidence_any_of"]
    require(isinstance(points, list) and points and all(map(nonempty, points)), f"{label}: missing required points")
    require(len(set(points)) == len(points), f"{label}: repeated required point")
    require(isinstance(routes, list) and routes, f"{label}: missing evidence alternatives")
    found = set()
    for route in routes:
        require(isinstance(route, dict) and set(route) == {"all_of"}, f"{label}: malformed evidence alternative")
        refs = route["all_of"]
        require(isinstance(refs, list) and refs, f"{label}: empty evidence alternative")
        seen = set()
        for ref in refs:
            require(isinstance(ref, dict) and set(ref) == {"page", "anchor"}, f"{label}: malformed reference")
            page, anchor = ref["page"], ref["anchor"]
            require(nonempty(page) and nonempty(anchor), f"{label}: empty page or anchor")
            require(page in sources and anchor in sources[page][1], f"{label}: reference missing from pinned HTML")
            require((page, anchor) not in seen, f"{label}: duplicate page and anchor")
            seen.add((page, anchor))
            found.add(sources[page][0])
    return found


def verify_holdout(path, sources, prior):
    ids, questions, intents = prior
    counts = Counter()
    covered = defaultdict(set)
    for number, row in enumerate(read_rows(path), 1):
        label = f"holdout row {number}"
        require(set(row) == ROW_FIELDS, f"{label}: invalid row fields")
        case_id = f"v11-holdout-{number:03d}"
        require(row["id"] == case_id and case_id not in ids, f"{label}: invalid or duplicate ID")
        require(nonempty(row["question"]), f"{label}: missing question")
        question = words(row["question"])
        require(question and question not in questions, f"{label}: duplicate or empty normalized question")
        require(nonempty(row["intent_group"]), f"{label}: missing intent")
        intent = words(row["intent_group"])
        require(intent and intent not in intents, f"{label}: duplicate or empty normalized intent")
        ids.add(case_id)
        questions.add(question)
        intents.add(intent)
        lang, status = row["language"], row["expected_status"]
        require(lang in ("vi", "en") and status in EXPECTED, f"{label}: unsupported language or status")
        counts[lang, status] += 1
        grade = row["grading"]
        require(isinstance(grade, dict) and set(grade) == RUBRIC_FIELDS[status], f"{label}: invalid rubric fields")
        if status == "answerable":
            covered[lang].update(verify_evidence(grade, sources, label))
        else:
            require(all(map(nonempty, grade.values())), f"{label}: missing clarification or scope reason")
    expected = {(lang, status): n for lang in ("vi", "en") for status, n in EXPECTED.items()}
    require(counts == expected, "Expected 18 answerable, 6 ambiguous, and 6 out-of-scope cases per language")
    modules = {module for module, _ in sources.values()}
    require(all(covered[lang] == modules for lang in ("vi", "en")), "Expected all eight modules in each language")
    return {
        lang: {status: counts[lang, status] for status in EXPECTED}
        for lang in ("vi", "en")
    }


def validate(bundle):
    manifest = read_json(bundle / "manifest.json")
    require(manifest["schema_version"] == 1 and manifest["reserved_for"] == "v1.1-objective-4", "Wrong bundle")
    require(digest(FREEZE) == manifest["week4_freeze_sha256"], "Week 4 freeze file differs")
    freeze = read_json(FREEZE)
    require(manifest["snapshot"] == freeze["snapshot"], "Snapshot pin differs from Week 4 freeze")
    path = bundle / "questions.jsonl"
    questions_hash = digest(path)
    require(questions_hash == manifest["questions_sha256"], "Holdout questions SHA-256 differs")
    sources = verify_snapshot(freeze)
    counts = verify_holdout(path, sources, verify_prior_inputs(manifest, freeze))
    require(counts == manifest["counts"], "Counts differ from the sealed manifest")
    return {
        "sha256": questions_hash,
        "manifest_sha256": digest(bundle / "manifest.json"),
        "rows": sum(sum(row.values()) for row in counts.values()),
        "counts": counts,
        "snapshot": freeze["snapshot"]["id"],
        "snapshot_pages_verified": len(sources),
        "normalized_overlap": 0,
        "prior_rows_checked": 80,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, default=BUNDLE)
    args = parser.parse_args()
    try:
        result = validate(args.bundle)
    except (OSError, KeyError, ValueError, TypeError) as error:
        parser.exit(1, f"Validation failed: {error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
