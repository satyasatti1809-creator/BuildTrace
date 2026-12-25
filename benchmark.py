"""Synthetic challenge set. No real CI or employer logs are included."""

import json
import os
import re
from pathlib import Path
from diagnosis import diagnose, numbered, RULES

cases = {
    "dependency": [
        "ModuleNotFoundError: yaml",
        "npm ERR! ERESOLVE constraint violation",
        "Cannot find module vite",
        "No matching distribution found for scipy",
        "Cannot resolve artifact dev.sample:client:jar",
    ],
    "compile": [
        "SyntaxError at config.py:17",
        "error TS2312 invalid interface",
        "javac: cannot find symbol Order",
        "unexpected token } at src/main.js",
        "error[E0382] use of moved value",
    ],
    "assertion": [
        "AssertionError: 4 != 3",
        "Expected 200 but got 500",
        "comparisonFailure in totals",
        "assert failed: balance == 0",
        "snapshot differs from reference",
    ],
    "timeout": [
        "Request timed out after 60s",
        "Deadline exceeded while waiting",
        "TimeoutError on checkout",
        "ReadTimeoutException after 45s",
        "runner stopped after exceeding 6h limit",
    ],
    "permissions": [
        "EACCES opening output",
        "Resource permission denied",
        "registry: unauthorized",
        "AccessDenied on object put",
        "HTTP 403 forbidden",
    ],
    "network": [
        "ENOTFOUND registry.npmjs.org",
        "Connection refused on port 6379",
        "fetch failed ECONNREFUSED",
        "could not resolve host mirror",
        "Name or service not known",
    ],
    "database": [
        "SQLSTATE 23505",
        "deadlock detected in update",
        "migration failed at V14",
        "relation accounts does not exist",
        "foreign key constraint violated on insert",
    ],
    "memory": [
        "Worker OOMKilled",
        "Java heap out of memory",
        "exit code 137",
        "allocation reached heap limit",
        "GC overhead limit exceeded",
    ],
}


def evaluate(model=False):
    rows = []
    for label, examples in cases.items():
        for i, cause in enumerate(examples):
            log = ["Starting job", "Restored cache", cause, "Process exited with code 1"]
            if i == 1:
                log[1] = "Warning: DNS lookup failed, recovered on retry"
            if i == 2:
                log[1] = "Warning: test helper timed out, retry succeeded"
            if i == 3:
                log.insert(3, "AssertionError: job failed")
            lines = numbered("\n".join(log))
            baseline = next(
                (k for item in log for k, v in RULES.items() if re.search(v, item, re.I)), "unknown"
            )
            try:
                answer = diagnose(lines, [], "", model=model)
            except (TypeError, ValueError, KeyError):
                answer = {"category": "unknown", "line": None}
            rows.append(
                dict(
                    expected=label,
                    log=log,
                    baseline=baseline,
                    predicted=answer["category"],
                    line=answer["line"],
                )
            )
    result = {
        "dataset": "synthetic-v1",
        "engine": os.environ.get("MODEL", "qwen2.5:3b") if model else "evidence rules",
        "cases": len(rows),
        "baseline_correct": sum(r["baseline"] == r["expected"] for r in rows),
        "category_correct": sum(r["predicted"] == r["expected"] for r in rows),
        "correct_with_exact_line": sum(r["predicted"] == r["expected"] and r["line"] == 3 for r in rows),
        "abstained": sum(r["predicted"] == "unknown" for r in rows),
    }
    print(json.dumps(result, indent=2))
    path = Path("model-results.json" if model else "rules-results.json")
    path.write_text(json.dumps(dict(summary=result, runs=rows), indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    evaluate(bool(os.getenv("OLLAMA_URL")))
