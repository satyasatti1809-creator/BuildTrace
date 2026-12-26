"""Validate every stored classification without network, database or model access."""

import hashlib
import json

from ci_steps import step_lines
from diagnosis import RULES
from real_jobs import DATA, REPORT, SOURCE
from score_real import ENGINES, render


def test_normalization():
    raw = (
        "2026-01-01T00:00:01.999Z skip\r\n"
        "2026-01-01T00:00:02.000Z \x1b[31mfirst\x1b[0m\r\n"
        "continuation\n  \n"
        "2026-01-01T00:00:04.999Z last\n"
        "2026-01-01T00:00:05.000Z skip\n"
    )
    assert step_lines(raw, "2026-01-01T00:00:02Z", "2026-01-01T00:00:04Z") == [
        "first",
        "continuation",
        "last",
    ]


def test_real_case_inventory():
    cases = json.loads(DATA.read_bytes())
    sources = [SOURCE.fullmatch(c["source"]).groups() for c in cases]
    repos, runs, jobs = map(set, zip(*sources, strict=True))
    pilot = json.loads((DATA.parent / "public-jobs.json").read_bytes())
    assert not jobs.intersection(c["source"].split("/")[-1] for c in pilot)
    assert len(repos) == 30
    assert len(runs) == len(jobs) == len(cases) == 138
    assert len({c["commit"] for c in cases}) == len({c["sha256"] for c in cases}) == 138
    assert sum(c["chars"] > 250000 for c in cases) == 20
    assert sum(c["label"] != "unknown" for c in cases) == 73
    assert {c["label"] for c in cases} == (set(RULES) - {"database", "memory"}) | {"unknown"}


def test_published_real_job_scores():
    cases = json.loads(DATA.read_bytes())
    report = json.loads(REPORT.read_bytes())
    context = json.loads((DATA.parent / "real-context.json").read_bytes())
    assert report["data_sha256"] == hashlib.sha256(DATA.read_bytes()).hexdigest()
    for i, (c, p, a) in enumerate(zip(cases, report["predictions"], context, strict=True), 1):
        assert i == c["case"] == p["case"] == a["case"]
        assert 1 <= c["reference"] <= c["lines"]
        for engine in ENGINES:
            category, line = p[engine]
            assert category in set(RULES) | {"unknown"}
            if category == "unknown":
                assert line is None
            else:
                assert 1 <= line <= c["lines"]
        if not a["reference_in_candidates"]:
            assert p["model"][1] != c["reference"]
    expected = render(cases, report, context)
    assert (DATA.parent / "REAL.md").read_text(encoding="utf8") == expected
    assert sum(a["truncated_from_tokens"] is not None for a in context) == 84
    assert sum(
        c["label"] != "unknown" and not a["reference_in_candidates"]
        for c, a in zip(cases, context, strict=True)
    ) == 12
    for engine, counts in (("model", (31, 12, 14)), ("rules", (19, 13, 46))):
        categories = exact = declined = 0
        for c, p in zip(cases, report["predictions"], strict=True):
            category, line = p[engine]
            if c["label"] == "unknown":
                declined += category == "unknown"
            elif category == c["label"]:
                categories += 1
                exact += line == c["reference"]
        assert (categories, exact, declined) == counts
