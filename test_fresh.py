import json

import diagnosis
from diagnosis import focused, numbered
from fresh_eval import DATA, ROOT
from score_fresh import ENGINES, REPORT, render


def test_middle_of_large_log():
    log = ["building"] * 1500
    log[735] = "error TS2322: incompatible types"
    log[3] = "##[warning] Connection refused"
    log[-1] = "Process completed with exit code 1"
    result = focused(numbered("\n".join(log)), [], "")
    assert result["line"] == 736
    assert result["category"] == "compile"
    assert result["quote"] == log[735]


def test_silence_and_conflict(monkeypatch):
    def reject(*args, **kwargs):
        raise AssertionError("Unexpected model call")

    monkeypatch.setattr(diagnosis, "diagnose", reject)
    for text in ["exit code 1", "timeout exceeded on attempt 1, retry succeeded", "echo Permission denied"]:
        assert focused(numbered(text), [], "", model=True)["category"] == "unknown"
    lines = numbered("SQLSTATE 42P01\nPermission denied")
    assert focused(lines, [], "")["category"] == "unknown"
    assert focused(lines, [{"message": "SQLSTATE 42P01"}], "")["category"] == "database"


def test_tiebreak_requires_grounding(monkeypatch):
    lines = numbered(("SQLSTATE 42P01" + "." * 300 + "\nPermission denied\n") * 10)

    def guess(items, *args, **kwargs):
        assert len(items) <= 6
        assert all(len(item["text"]) <= 150 for item in items)
        return {"category": "database", "line": 2}

    monkeypatch.setattr(diagnosis, "diagnose", guess)
    assert focused(lines, [], "", model=True)["category"] == "unknown"
    monkeypatch.setattr(diagnosis, "diagnose", lambda *a, **kw: {"category": "database", "line": 1})
    result = focused(lines, [], "", model=True)
    assert result["quote"] == lines[0]["text"]


def test_fresh_cohort():
    cases = json.loads(DATA.read_bytes())
    earlier = json.loads((ROOT / "real-jobs.json").read_bytes())
    pilot = json.loads((ROOT / "public-jobs.json").read_bytes())
    assert len(cases) == 120
    assert len({c["source"].split("/actions/")[0] for c in cases}) == 24
    for field in ("commit", "sha256"):
        vals = {c[field] for c in cases}
        assert len(vals) == 120
        assert vals.isdisjoint(c[field] for c in earlier)
    runs = {c["source"].split("/job/")[0] for c in cases}
    assert len(runs) == 120
    assert runs.isdisjoint(c["source"].split("/job/")[0] for c in earlier + pilot)
    assert sum(c["label"] != "unknown" for c in cases) == 66


def test_fresh_report():
    cases = json.loads(DATA.read_bytes())
    report = json.loads(REPORT.read_bytes())
    for c, p in zip(cases, report["predictions"], strict=True):
        assert 1 <= c["reference"] <= c["lines"]
        for e in ENGINES:
            category, line = p[e]
            if category == "unknown":
                assert line is None
            else:
                assert category in diagnosis.RULES and 1 <= line <= c["lines"]
        if p["ranked"][0] != "unknown":
            assert p["hybrid"] == p["ranked"]
    assert render(report) == (ROOT / "FRESH.md").read_text(encoding="utf8")
