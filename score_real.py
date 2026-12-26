"""Offline scoring for frozen job references and saved predictions."""

import argparse
import hashlib
import json
from pathlib import Path

from real_jobs import DATA, REPORT

ENGINES = ("model", "rules")


def pct(n, total):
    return f"{n}/{total} ({n / total:.1%})" if total else "n/a"


def compare(rows, name):
    pairs = [(gold, pred[name]) for gold, pred in rows]
    supported = [(c, p) for c, p in pairs if c["label"] != "unknown"]
    unknown = len(rows) - len(supported)
    correct = sum(c["label"] == p[0] for c, p in supported)
    exact = sum([c["label"], c["reference"]] == p for c, p in supported)
    abstained = sum(p[0] == "unknown" for c, p in supported)
    rejected = sum(c["label"] == "unknown" and p[0] == "unknown" for c, p in pairs)
    return [
        pct(correct + rejected, len(rows)),
        pct(correct, len(supported)),
        pct(exact, len(supported)),
        pct(abstained, len(supported)),
        pct(rejected, unknown),
        pct(unknown - rejected, unknown),
    ]


def render(cases, results, audit=None):
    rows = list(zip(cases, results["predictions"], strict=True))
    if any(c["case"] != p["case"] for c, p in rows):
        raise ValueError("Mismatched case IDs")
    known = [(c, p) for c, p in rows if c["label"] != "unknown"]
    lines = [
        "# Failed job results",
        "",
        "See the [sampling and scoring notes](METHOD.md) before interpreting these numbers. Each link below opens a public job. The local evaluation passed the same normalized step to both classifiers. Neither received the reference answer.",
        "",
        "| Metric | Qwen 2.5 3B | Rules |",
        "| --- | ---: | ---: |",
    ]
    metrics = [
        "All jobs, including correct abstentions",
        "Supported cases, category correct",
        "Supported cases, category and reference line correct",
        "Supported cases, abstained",
        "Unsupported or unclear, correctly abstained",
        "Unsupported or unclear, assigned a category",
    ]
    for title, m, r in zip(metrics, *[compare(rows, e) for e in ENGINES], strict=True):
        lines.append(f"| {title} | {m} | {r} |")
    lines.extend(
        [
            "",
            "## Where each classifier helped",
            "",
            "Category matches on supported failures, counting abstentions as misses.",
            "",
            "| Reference or input group | Qwen 2.5 3B | Rules |",
            "| --- | ---: | ---: |",
        ]
    )
    groups = [
        (label, [(c, p) for c, p in known if c["label"] == label])
        for label in sorted({c["label"] for c, p in known})
    ]
    groups.extend(
        [
            ("Up to 250 lines", [(c, p) for c, p in known if c["lines"] <= 250]),
            ("Over 250 lines", [(c, p) for c, p in known if c["lines"] > 250]),
            ("Within the API character limit", [(c, p) for c, p in known if c["chars"] <= 250000]),
            ("Over the API character limit", [(c, p) for c, p in known if c["chars"] > 250000]),
        ]
    )
    if audit is not None:
        truncated = {a["case"] for a in audit if a["truncated_from_tokens"] is not None}
        groups.extend(
            [
                ("Ollama truncated the prompt", [(c, p) for c, p in known if c["case"] in truncated]),
                ("No prompt truncation warning", [(c, p) for c, p in known if c["case"] not in truncated]),
            ]
        )
    for title, group in groups:
        m, r = [compare(group, e)[1] for e in ENGINES]
        lines.append(f"| {title} | {m} | {r} |")
    wins = [0] * 4
    for c, p in known:
        wins[2 * (p["model"][0] != c["label"]) + (p["rules"][0] != c["label"])] += 1
    lines.extend(
        [
            "",
            f"Both classifiers got {wins[0]} categories right. Only Qwen got {wins[1]} right, only rules got {wins[2]} right, and both missed {wins[3]}.",
            "",
            "## All jobs",
            "",
            "Each number after a category denotes a one-based line in the normalized step. The reference column for an unknown case explains the abstention. Unknown cases have no scored reference line. Some jobs have multiple valid citations, so strict matches can undercount useful evidence.",
            "",
            "| Case | Job | Reference | Qwen | Rules | Reason |",
            "| ---: | --- | --- | --- | --- | --- |",
        ]
    )

    def fmt(label, line):
        return label if label == "unknown" else f"{label} L{line}"

    for c, p in rows:
        repo = c["source"].split("/actions/")[0].split("github.com/")[1]
        lines.append(
            f"| {c['case']} | [{repo}]({c['source']}) | {fmt(c['label'], c['reference'])} | {fmt(*p['model'])} | {fmt(*p['rules'])} | {c['reason']} |"
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", nargs="?", type=Path, default=REPORT)
    args = parser.parse_args()
    audit = (
        json.loads((DATA.parent / "real-context.json").read_bytes())
        if args.report.resolve() == REPORT.resolve()
        else None
    )
    report = json.loads(args.report.read_bytes())
    if report["data_sha256"] != hashlib.sha256(DATA.read_bytes()).hexdigest():
        parser.error("Report does not match the frozen job list")
    print(render(json.loads(DATA.read_bytes()), report, audit), end="")
