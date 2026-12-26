"""Rebuild failed-step input from GitHub Actions job logs without executing it."""

import hashlib
import re

STAMP = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.\d+)?Z\s?")
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def step_lines(log, start, end):
    """Use the API's inclusive, second-resolution step boundaries."""
    lines = []
    active = False
    for raw in log.lstrip("\ufeff").split("\n"):
        m = STAMP.match(raw)
        if m:
            active = start[:19] <= m[1] <= end[:19]
            raw = raw[m.end() :]
        if active:
            line = ANSI.sub("", raw).replace("\x00", "").strip()
            if line:
                lines.append(line)
    return lines


def fingerprint(lines):
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()
