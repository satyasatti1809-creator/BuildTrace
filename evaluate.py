"""Evaluate synthetic CI cases, keeping expected labels out of the inference call."""

import argparse
import hashlib
import importlib.util
import json
import os
import random
import re
import subprocess
from pathlib import Path

import httpx

from diagnosis import RULES, diagnose, numbered

ROOT = Path(__file__).parent / "evaluation"
DATA = ROOT / "cases.json"
REVISION = "a0a92a5"


def generate():
    signatures = json.loads((ROOT / "signatures.json").read_text(encoding="utf8"))
    rng = random.Random(73401)
    before = [
        "Initializing runner",
        "Checkout complete",
        "Starting worker",
        "Loading job settings",
        "Restored build cache",
        "Run validation",
        "Upload previous artifacts",
        "Preparing workspace",
    ]
    warnings = [
        "Warning: DNS lookup failed; recovered on retry",
        "Warning: previous worker timed out; retry succeeded",
        "Permission denied on optional cache, recovered with fallback",
        "Warning: connection refused on first probe, passed on retry",
        "Warning: migration failed in previous run, recovered",
        "Warning: insufficient cache space, using temporary workspace",
        "Warning: cache miss",
        "Warning: deprecated toolchain",
    ]
    secondary = [
        "AssertionError: stage did not complete",
        "Cleanup timed out",
        "Post job: cannot find module for coverage report",
        "Artifact upload skipped",
        "Worker stopped",
        "Skipping remaining steps",
    ]
    rows = []
    for label, messages in signatures.items():
        for i, message in enumerate(messages):
            log = rng.sample(before, rng.randint(1, 7))
            if i % 4:
                log.insert(rng.randint(0, len(log)), rng.choice(warnings))
            prefix = rng.choice(["", "##[error]", "[runner] ", "stderr | ", "Error: "])
            line = len(log) + 1
            log.append(prefix + message)
            log.extend(rng.sample(secondary, rng.randrange(3)))
            log.append("Process completed with exit code 1")
            rows.append(dict(log=log, expected=label, line=line))
    rng.shuffle(rows)
    return rows


def score(run):
    rows = json.loads(DATA.read_text(encoding="utf8"))
    results = []
    for idx, row in enumerate(rows):
        lines = numbered("\n".join(row["log"]))
        label, n = run(lines)
        results.append(
            {
                "case": idx + 1,
                "predicted": label,
                "line": n,
                "correct": label == row["expected"],
                "exact": label == row["expected"] and n == row["line"],
            }
        )
    return {
        "cases": len(rows),
        "correct": sum(x["correct"] for x in results),
        "correct_and_cited": sum(x["exact"] for x in results),
        "abstained": sum(x["predicted"] == "unknown" for x in results),
        "by_category": {
            k: sum(x["correct"] and r["expected"] == k for x, r in zip(results, rows)) for k in RULES
        },
        "predictions": results,
    }


def baseline(lines):
    for item in lines:
        for k, pattern in RULES.items():
            if re.search(pattern, item["text"], re.I):
                return k, item["line"]
    return "unknown", None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("engine", choices=["generate", "first", "rules", "model", "original"])
    args = parser.parse_args()
    if args.engine == "generate":
        DATA.write_text(json.dumps(generate(), indent=2) + "\n", encoding="utf8", newline="\n")
        return
    use_model = args.engine in {"model", "original"}
    metadata = {"engine": args.engine, "data_sha256": hashlib.sha256(DATA.read_bytes()).hexdigest()}
    inference = diagnose
    if use_model:
        url = os.environ["OLLAMA_URL"].rstrip("/")
        model = os.getenv("MODEL", "qwen2.5:3b")
        tags = httpx.get(url + "/api/tags").raise_for_status().json()["models"]
        metadata.update(
            model=model,
            digest=next(t["digest"] for t in tags if t["name"] == model),
            ollama=httpx.get(url + "/api/version").raise_for_status().json()["version"],
        )
    if args.engine == "original":
        spec = importlib.util.find_spec("original_diagnosis")
        if not spec or not spec.origin:
            raise SystemExit("Export the archived classifier first. See README.md.")
        source = subprocess.check_output(["git", "show", REVISION + ":diagnosis.py"])
        if Path(spec.origin).read_bytes().replace(b"\r\n", b"\n") != source:
            raise ValueError("Original implementation differs from " + REVISION)
        import original_diagnosis

        inference = original_diagnosis.diagnose

    def predict(lines):
        if args.engine == "first":
            return baseline(lines)
        answer = inference(lines, [], "", model=use_model)
        return answer["category"], answer["line"]

    report = {**metadata, **score(predict)}
    print(json.dumps({k: v for k, v in report.items() if k != "predictions"}, indent=2))
    (ROOT / (args.engine + ".json")).write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf8", newline="\n"
    )


if __name__ == "__main__":
    main()
