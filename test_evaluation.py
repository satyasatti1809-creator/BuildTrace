"""The CI runner checks the saved model predictions without a model download."""

import hashlib
import json
from collections import Counter

import pytest

from diagnosis import diagnose, numbered
from evaluate import DATA, ROOT, generate


def test_dataset_is_fixed_and_balanced():
    cases = json.loads(DATA.read_text())
    assert cases == generate()
    assert Counter(x["expected"] for x in cases) == {
        key: 20
        for key in (
            "timeout",
            "permissions",
            "network",
            "database",
            "dependency",
            "memory",
            "compile",
            "assertion",
        )
    }
    assert len({tuple(case["log"]) for case in cases}) == 160
    assert len({case["line"] for case in cases}) >= 7
    assert len({case["log"][case["line"] - 1] for case in cases}) == 160


@pytest.mark.parametrize("engine", ["first", "rules", "model", "original"])
def test_rescore(engine):
    cases = json.loads(DATA.read_text())
    report = json.loads((ROOT / f"{engine}.json").read_text())
    assert report["data_sha256"] == hashlib.sha256(DATA.read_bytes()).hexdigest()
    assert len(report["predictions"]) == report["cases"] == len(cases)
    correct = exact = abstained = 0
    by_label = Counter()
    for i, (gold, output) in enumerate(zip(cases, report["predictions"]), 1):
        assert i == output["case"]
        hit = gold["expected"] == output["predicted"]
        cited = hit and gold["line"] == output["line"]
        assert hit == output["correct"]
        assert cited == output["exact"]
        if output["line"] is not None:
            assert 1 <= output["line"] <= len(gold["log"])
        correct += hit
        by_label[gold["expected"]] += hit
        exact += cited
        abstained += output["predicted"] == "unknown"
    assert report["correct"] == correct
    assert report["correct_and_cited"] == exact
    assert report["abstained"] == abstained
    assert report["by_category"] == by_label


def test_model_gets_original_numbers_without_recovered_warnings(monkeypatch):
    import httpx

    monkeypatch.setenv("OLLAMA_URL", "http://localhost")

    def reply(url, **kwargs):
        request = kwargs["json"]
        content = request["messages"][-1]["content"]
        assert "recovered" not in content
        assert request["format"]["properties"]["line"]["enum"] == [1, 3]
        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={"message": {"content": '{"category":"network","line":3}'}},
        )

    monkeypatch.setattr(httpx, "post", reply)
    answer = diagnose(numbered("starting\nrecovered on retry\nDNS failure"), [], "", model=True)
    assert answer["line"] == 3 and answer["quote"] == "DNS failure"


def test_recovered_only_does_not_invoke_model():
    assert diagnose(numbered("Warning: recovered on retry"), [], "", model=True)["category"] == "unknown"
