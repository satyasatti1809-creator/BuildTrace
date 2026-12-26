"""Rescore all predictions without network or model access."""

import hashlib
import json
import sys
from pathlib import Path

from fresh_eval import DATA, ROOT
from score_real import compare

ENGINES = ("rules", "model", "ranked", "hybrid")
REPORT = ROOT / "fresh-predictions.json"


def render(report):
    if report["data_sha256"] != hashlib.sha256(DATA.read_bytes()).hexdigest():
        raise ValueError("Wrong dataset")
    rows = list(zip(json.loads(DATA.read_bytes()), report["predictions"], strict=True))
    if any(c["case"] != p["case"] for c, p in rows):
        raise ValueError("Cases out of order")
    lines = [
        "# Fresh CI results",
        "",
        "[Method, sampling and limitations](FRESH-METHOD.md) · [Inputs and references](fresh-jobs.json) · [Saved predictions](fresh-predictions.json)",
        "",
    ]
    for title, subset in [
        ("All failed jobs", rows),
        ("Inputs within the web API limit", [(c, p) for c, p in rows if c["chars"] <= 250000]),
    ]:
        lines += [
            "## " + title,
            "",
            "| Metric | Previous rules | Previous Qwen | Ranked | Ranked + Qwen tie-break |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
        labels = [
            "Overall agreement",
            "Supported category correct",
            "Supported category and line correct",
            "Supported but declined",
            "Correctly declined",
            "Unsupported but classified",
        ]
        for label, *values in zip(labels, *[compare(subset, e) for e in ENGINES], strict=True):
            lines.append("| " + " | ".join([label, *values]) + " |")
        lines.append("")
    lines += [
        "## Category accuracy on supported jobs",
        "",
        "| Group | Previous rules | Previous Qwen | Ranked | Ranked + Qwen tie-break |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for label in sorted({c["label"] for c, p in rows} - {"unknown"}):
        group = [(c, p) for c, p in rows if c["label"] == label]
        lines.append("| " + " | ".join([label] + [compare(group, e)[1] for e in ENGINES]) + " |")
    lines += [
        "",
        "## Job audit",
        "",
        "L denotes a normalized line number. Unknown means abstention. Click a project name to inspect the source job.",
        "",
        "| Case | Job | Reference | Previous rules | Previous Qwen | Ranked | Ranked + Qwen | Reason |",
        "| ---: | --- | --- | --- | --- | --- | --- | --- |",
    ]

    def fmt(name, n):
        return name if name == "unknown" else f"{name} L{n}"

    for c, p in rows:
        repo = c["source"].split("/actions/")[0].split("github.com/")[1]
        cells = [
            str(c["case"]),
            f"[{repo}]({c['source']})",
            fmt(c["label"], c["reference"]),
            *[fmt(*p[e]) for e in ENGINES],
            c["reason"],
        ]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(render(json.loads((Path(sys.argv[1]) if len(sys.argv) > 1 else REPORT).read_bytes())), end="")
