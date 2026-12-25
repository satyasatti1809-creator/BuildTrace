from fastapi.testclient import TestClient
from app import app
from diagnosis import diagnose, numbered


def test_import_and_review():
    with TestClient(app) as client:
        span = {"name": "db", "status": {"code": 2, "message": "relation users does not exist"}}
        payload = {
            "job": "ci",
            "log": "warning: timed out\nSQLSTATE 42P01\ntoken=hidden",
            "diff": "+ users",
            "otlp": {"resourceSpans": [{"scopeSpans": [{"spans": [span]}]}]},
        }
        r = client.post("/api/runs", json=payload)
        assert r.status_code == 201, r.text
        result = r.json()["result"]
        assert result["category"] == "database" and result["line"] == 2
        url = "/api/runs/" + r.json()["id"]
        assert "hidden" not in client.get(url).text
        assert client.get(url + "/handoff").status_code == 403
        assert client.post(url + "/approved").is_success
        assert client.get(url + "/handoff").is_success
        assert client.post(url + "/rejected").status_code == 409
        assert client.post(url + "/analyze").is_success
        assert client.get(url + "/handoff").status_code == 403


def test_abstain():
    assert diagnose(numbered("job failed"), [], "")["category"] == "unknown"


def test_compose_startup_regression():
    from pathlib import Path

    log = Path("examples/compose-startup.log.txt").read_text(encoding="utf-8")
    finding = diagnose(numbered(log), [], "")
    assert finding["category"] == "network"
    assert finding["line"] == 3
    assert finding["quote"].endswith("Connection reset by peer")


def test_model_cannot_invent_line(monkeypatch):
    import httpx

    monkeypatch.setenv("OLLAMA_URL", "http://localhost")

    def fake(*args, **kwargs):
        return httpx.Response(
            200,
            request=httpx.Request("POST", "http://localhost"),
            json={"message": {"content": '{"category":"memory","line":999}'}},
        )

    monkeypatch.setattr(httpx, "post", fake)
    assert diagnose(numbered("oomkilled"), [], "", model=True)["category"] == "unknown"
