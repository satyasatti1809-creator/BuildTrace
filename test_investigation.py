import asyncio
import json

import diagnosis
import pytest
from app import app
from fastapi.testclient import TestClient
from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import (
    ExportTraceServiceRequest,
)
from public_jobs import ROOT, replay


def test_export_invalidates_handoff_and_retries_are_safe(monkeypatch):
    monkeypatch.delenv("OLLAMA_URL", raising=False)
    with TestClient(app) as client:
        run = client.post("/api/runs", json={"job": "api", "log": "SQLSTATE 42P01"}).json()
        assert run["result"]["tools"] == ["log_lines"]
        url = "/api/runs/" + run["id"]
        assert client.post(url + "/approved").is_success
        headers = {"X-BuildTrace-Run-ID": run["id"]}
        batch = ExportTraceServiceRequest()
        span = batch.resource_spans.add().scope_spans.add().spans.add(name="read")
        span.trace_id, span.span_id = b"a" * 16, b"b" * 8
        span.status.code, span.status.message = 2, "token=hidden"
        payload = {
            "resourceSpans": [
                {
                    "scopeSpans": [
                        {
                            "spans": [
                                {
                                    "name": "read",
                                    "traceId": span.trace_id.hex(),
                                    "spanId": span.span_id.hex(),
                                    "status": {"code": 2, "message": "token=hidden"},
                                }
                            ]
                        }
                    ]
                }
            ]
        }
        assert client.post("/v1/traces", headers=headers, json=payload).json() == {}
        assert client.get(url + "/handoff").status_code == 403
        assert client.post(url + "/approved").status_code == 409
        assert client.post(url + "/analyze").json()["result"]["tools"] == ["log_lines", "failed_spans"]
        assert client.post(url + "/approved?revision=1").status_code == 409
        assert client.post(url + "/approved").is_success
        proto = {**headers, "content-type": "application/x-protobuf"}
        result = client.post("/v1/traces", headers=proto, content=batch.SerializeToString())
        assert result.is_success and result.content == b""
        assert client.get(url + "/handoff").is_success
        span.span_id = b"c" * 8
        assert client.post("/v1/traces", headers=proto, content=batch.SerializeToString()).is_success
        assert client.get(url + "/handoff").status_code == 403
        data = client.get(url)
        assert len(data.json()["spans"]) == 2 and "hidden" not in data.text
        assert client.post("/v1/traces", headers=proto, content=b"bad").status_code == 400
        assert client.post("/v1/traces", headers=headers, json={}).status_code == 400
        assert client.post("/v1/traces", json=payload).status_code == 400
        assert client.post("/v1/traces", headers=headers, content=b"bad").status_code == 415


@pytest.mark.parametrize(
    "choices,expected",
    [
        (["finish"], ["log_lines"]),
        (["source_diff", "source_diff"], ["log_lines", "source_diff"]),
        (["invalid"], ["log_lines"]),
        (["failed_spans", "source_diff"], ["log_lines", "failed_spans", "source_diff"]),
    ],
)
def test_bounded_planning(monkeypatch, choices, expected):
    monkeypatch.setenv("OLLAMA_URL", "http://localhost")
    monkeypatch.setattr(diagnosis, "read", lambda _: {"spans": [{"failed": True}], "diff": "patch"})
    calls = []

    async def tool(name, args):
        calls.append(name)
        return {
            "log_lines": [{"line": 1, "text": "SQLSTATE"}],
            "failed_spans": [{"failed": True, "message": "SQLSTATE"}],
            "source_diff": "patch",
        }[name]

    async def choose(observed, available):
        assert list(observed) == calls
        assert not set(calls).intersection(available)
        return choices.pop(0)

    monkeypatch.setattr(diagnosis.tools, "call_tool", tool)
    monkeypatch.setattr(diagnosis, "plan", choose)
    monkeypatch.setattr(diagnosis, "diagnose", lambda *args, **kwargs: {})
    assert asyncio.run(diagnosis.investigate("id"))["tools"] == calls == expected


def test_public_job_predictions():
    cases = json.loads((ROOT / "public-jobs.json").read_text())
    report = json.loads((ROOT / "public-predictions.json").read_text())
    assert list(replay(False)) == report["rules"]
    for engine, scores in report.items():
        pairs = list(zip(cases, scores, strict=True))
        assert sum(c["category"] == p["category"] for c, p in pairs) == (4 if engine == "rules" else 3)
        assert sum(
            c["line"] is not None and (c["category"], c["line"]) == (p["category"], p["line"])
            for c, p in pairs
        ) == (2 if engine == "rules" else 1)
