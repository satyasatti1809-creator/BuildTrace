"""Compare four classifier configurations against the frozen second cohort."""

import argparse
import hashlib
import json
import logging
import os
from pathlib import Path

import httpx
from diagnosis import focused
from real_jobs import MODEL, ROOT, load_lines, predict

DATA = ROOT / "fresh-jobs.json"


def compare(directory, output):
    logging.getLogger("httpx").setLevel(logging.WARNING)
    url = os.environ["OLLAMA_URL"].rstrip("/")
    if os.getenv("MODEL", MODEL) != MODEL:
        raise ValueError(MODEL)
    models = httpx.get(url + "/api/tags").raise_for_status().json()["models"]
    digest = next(m["digest"] for m in models if m["name"] == MODEL)
    report = {
        "model": MODEL,
        "digest": digest,
        "ollama": httpx.get(url + "/api/version").json()["version"],
        "data_sha256": hashlib.sha256(DATA.read_bytes()).hexdigest(),
        "predictions": [],
    }
    for c in json.loads(DATA.read_bytes()):
        lines = load_lines(c, directory, fresh=True)
        row = {"case": c["case"], "rules": predict(lines, False), "model": predict(lines, True)}
        for engine in ("ranked", "hybrid"):
            r = focused(lines, [], "", model=engine == "hybrid")
            row[engine] = [r["category"], r["line"]]
        report["predictions"].append(row)
        output.with_suffix(".partial").write_text(json.dumps(report))
        print(c["case"], flush=True)
    output.write_text(json.dumps(report, indent=2) + "\n", newline="")
    output.with_suffix(".partial").unlink()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--logs", type=Path)
    p.add_argument("--output", type=Path, default=Path("replay.json"))
    args = p.parse_args()
    compare(args.logs, args.output)
