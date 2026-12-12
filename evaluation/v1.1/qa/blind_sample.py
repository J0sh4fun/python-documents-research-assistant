"""Create opaque review packets for the preselected dev sample."""

import argparse
import json
from pathlib import Path
from random import SystemRandom

from verify import read_jsonl, require


SAMPLE = ("dev-003", "dev-008", "dev-011", "dev-017", "dev-026",
          "dev-027", "dev-030", "dev-033", "dev-036", "dev-040")


def trace(calls):
    stages = []
    for call in calls:
        data = json.loads(call["request"]["messages"][1]["content"])
        data.pop("question")
        response = call["response"]
        try:
            reply = json.loads(response["message"]["content"])
        except (KeyError, ValueError, TypeError):
            reply = None
        stages.append({"input": data, "reply": reply, "error": call["error"]})
    return stages


def packets(run_dir):
    entries = []
    for mode in ("top3", "oracle"):
        for row in read_jsonl(run_dir / mode / "results.jsonl"):
            if row["case"]["id"] in SAMPLE:
                entries.append((mode, row))
    require(len(entries) == 16, "Expected 16 sample packets")
    SystemRandom().shuffle(entries)
    for number, (mode, row) in enumerate(entries, 1):
        code = f"B{number:02d}"
        yield {"id": code, "case": row["case"],
               "contexts": [{key: chunk[key] for key in ("id", "url", "name", "signature", "source_text")}
                            for chunk in row["contexts"]],
               "answer": row["answer"], "error": row["error"], "trace": trace(row["model_calls"])}, {
                   "id": code, "mode": mode, "dev_id": row["case"]["id"],
               }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("blind_dir", type=Path)
    args = parser.parse_args()
    sample = list(packets(args.run_dir))
    args.blind_dir.mkdir(parents=True, exist_ok=False)
    for (packet, key) in sample:
        (args.blind_dir / f"{packet['id']}.json").write_text(
            json.dumps(packet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (args.blind_dir / "key.json").write_text(
        json.dumps([key for _, key in sample], indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Prepared {len(sample)} opaque review packets")


if __name__ == "__main__":
    main()
