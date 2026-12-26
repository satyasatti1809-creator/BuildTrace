"""Replay the small set of real CI excerpts without fetching or executing job content."""

import json
import os
from pathlib import Path

from diagnosis import diagnose, numbered

ROOT = Path(__file__).parent / "evaluation"


def replay(model):
    for case in json.loads((ROOT / "public-jobs.json").read_text()):
        finding = diagnose(numbered("\n".join(case["lines"])), [], "", model=model)
        yield {key: finding[key] for key in ("category", "line")}


if __name__ == "__main__":
    if os.getenv("MODEL", "qwen2.5:3b") != "qwen2.5:3b":
        raise SystemExit("Use MODEL=qwen2.5:3b to reproduce the published comparison.")
    report = {"rules": list(replay(False)), "qwen2.5:3b": list(replay(True))}
    (ROOT / "public-predictions.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)
