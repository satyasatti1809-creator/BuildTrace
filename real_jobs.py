"""Evaluate the unchanged BuildTrace classifiers on actual failed job steps."""

import argparse
import hashlib
import json
import logging
import os
import re
import subprocess
from pathlib import Path

import httpx
from app import clean
from ci_steps import fingerprint, step_lines
from diagnosis import diagnose

ROOT = Path(__file__).parent / "evaluation"
DATA = ROOT / "real-jobs.json"
REPORT = ROOT / "real-predictions.json"
MODEL = "qwen2.5:3b"
SOURCE = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/actions/runs/(\d+)/job/(\d+)")


def load_lines(case, directory, *, fresh=False):
    repo, _, job = SOURCE.fullmatch(case["source"]).groups()
    if directory:
        data = (directory / (job + ".txt")).read_bytes()
    else:
        data = subprocess.check_output(["gh", "api", f"repos/{repo}/actions/jobs/{job}/logs"])
    raw = step_lines(data.decode("utf-8-sig", "replace"), case["start"], case["end"])
    if fresh:
        raw = [re.sub(r"(?i)(--(?:token|password|secret|api-key)[ =]+)\S+", r"\1[filtered]", s) for s in raw]
    lines = [clean(s) for s in raw]
    if fingerprint(lines) != case["sha256"]:
        raise ValueError(f"Input mismatch for case {case['case']}")
    return [{"line": i, "text": t} for i, t in enumerate(lines, 1)]


def predict(lines, model):
    finding = diagnose(lines, [], "", model=model)
    return [finding["category"], finding["line"]]


def run(directory, output):
    logging.getLogger("httpx").setLevel(logging.WARNING)
    url = os.environ["OLLAMA_URL"].rstrip("/")
    if os.getenv("MODEL", MODEL) != MODEL:
        raise ValueError("Expected " + MODEL)
    models = httpx.get(url + "/api/tags").raise_for_status().json()["models"]
    digest = next(m["digest"] for m in models if m["name"] == MODEL)
    meta = {
        "data_sha256": hashlib.sha256(DATA.read_bytes()).hexdigest(),
        "classifier_sha256": hashlib.sha256((ROOT.parent / "diagnosis.py").read_bytes()).hexdigest(),
        "ollama": httpx.get(url + "/api/version").raise_for_status().json()["version"],
        "model": MODEL,
        "digest": digest,
    }
    checkpoint = output.with_suffix(".partial")
    saved = {}
    if checkpoint.exists():
        header, *rows = checkpoint.read_text().splitlines()
        if json.loads(header) != meta:
            raise ValueError("Existing checkpoint belongs to a different run")
        saved = {r["case"]: r for r in map(json.loads, rows)}
    else:
        checkpoint.write_text(json.dumps(meta) + "\n")
    cases = json.loads(DATA.read_bytes())
    with checkpoint.open("a") as f:
        for case in cases:
            i = case["case"]
            if i in saved:
                continue
            lines = load_lines(case, directory)
            prediction = {"case": i, "rules": predict(lines, False), "model": predict(lines, True)}
            f.write(json.dumps(prediction) + "\n")
            f.flush()
            saved[i] = prediction
            print(f"{i}/{len(cases)}", flush=True)
    result = {**meta, "predictions": [saved[c["case"]] for c in cases]}
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8", newline="")
    checkpoint.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--logs", type=Path, help="Directory of local job-id.txt files, otherwise use gh api")
    parser.add_argument("--output", type=Path, default=Path("replay.json"))
    args = parser.parse_args()
    run(args.logs, args.output)
