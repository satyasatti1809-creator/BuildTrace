import json
import re
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4

import httpx
from diagnosis import connect, investigate, read
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.staticfiles import StaticFiles
from google.protobuf.message import DecodeError
from mcp.server.fastmcp.exceptions import ToolError
from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import (
    ExportTraceServiceRequest,
)
from psycopg.types.json import Jsonb
from pydantic import BaseModel, Field


class Build(BaseModel):
    job: str = Field(min_length=1, max_length=120)
    log: str = Field(min_length=1, max_length=250000)
    diff: str = Field(default="", max_length=50000)
    otlp: dict = Field(default_factory=dict)


def clean(text):
    text = re.sub(
        r"(?i)((?:authorization|token|password|secret|api[_-]?key)\s*[:=]\s*)[^\r\n]+", r"\1[filtered]", text
    )
    return re.sub(r"gh[pousr]_[\w]+|github_pat_[\w]+", "[filtered]", text).replace("\x00", "")


def summaries(otlp, live=False):
    spans = []
    for group in otlp.get("resourceSpans", []):
        for scope in group.get("scopeSpans", []):
            for span in scope.get("spans", []):
                status = span.get("status", {})
                identity = {}
                if live:
                    for key, size in (("traceId", 32), ("spanId", 16)):
                        value = span[key].lower()
                        if len(value) != size or not re.fullmatch("[0-9a-f]+", value) or not int(value, 16):
                            raise ValueError("Invalid span identity")
                        identity[key] = value
                spans.append(
                    {
                        **identity,
                        "name": clean(str(span["name"]))[:160],
                        "message": clean(str(status.get("message", "")))[:400],
                        "failed": status.get("code") in [2, "STATUS_CODE_ERROR"],
                    }
                )
    return spans


def evidence(build):
    return {"log": clean(build.log), "diff": clean(build.diff), "spans": summaries(build.otlp)[:500]}


@asynccontextmanager
async def lifespan(app):
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS runs (
            id text primary key, job text, evidence jsonb, result jsonb,
            created timestamptz default now(), review text default 'pending',
            reviewed timestamptz)""")
        db.execute("ALTER TABLE runs ADD COLUMN IF NOT EXISTS revision bigint NOT NULL DEFAULT 0")
    yield


app = FastAPI(title="BuildTrace", lifespan=lifespan)


@app.post("/v1/traces")
async def receive(request: Request):
    ident = request.headers.get("x-buildtrace-run-id")
    if not ident:
        raise HTTPException(400, "Set X-BuildTrace-Run-ID to the imported run ID")
    kind = request.headers.get("content-type", "").split(";")[0].strip().lower()
    if (
        kind not in ("application/json", "application/x-protobuf")
        or request.headers.get("content-encoding", "identity") != "identity"
    ):
        raise HTTPException(415, "Send uncompressed OTLP/HTTP JSON or protobuf")
    body = bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body) > 1048576:
            raise HTTPException(413, "Maximum batch size is 1 MiB")
    try:
        if kind == "application/json":
            payload = json.loads(body)
            if not isinstance(payload.get("resourceSpans"), list):
                raise ValueError()
        else:
            batch = ExportTraceServiceRequest.FromString(bytes(body))
            payload = {
                "resourceSpans": [
                    {
                        "scopeSpans": [
                            {
                                "spans": [
                                    {
                                        "traceId": s.trace_id.hex(),
                                        "spanId": s.span_id.hex(),
                                        "name": s.name,
                                        "status": {"code": s.status.code, "message": s.status.message},
                                    }
                                    for resource in batch.resource_spans
                                    for scope in resource.scope_spans
                                    for s in scope.spans
                                ]
                            }
                        ]
                    }
                ]
            }
        incoming = summaries(payload, live=True)
    except (KeyError, TypeError, AttributeError, ValueError, DecodeError, RecursionError):
        raise HTTPException(400, "Invalid OTLP trace batch")
    with connect() as db:
        row = db.execute("select evidence from runs where id=%s for update", (ident,)).fetchone()
        if not row:
            raise HTTPException(404, "Unknown run")
        data = row[0]
        spans = data["spans"]
        before = len(spans)
        seen = {(s.get("traceId"), s.get("spanId")) for s in spans}
        for span in incoming:
            key = (span["traceId"], span["spanId"])
            if key not in seen:
                spans.append(span)
                seen.add(key)
        if len(spans) > 500:
            raise HTTPException(413, "Maximum 500 spans per run")
        if len(spans) > before:
            db.execute(
                """update runs set evidence=%s,revision=revision+1,result=null,
                       review='pending',reviewed=null where id=%s""",
                (Jsonb(data), ident),
            )
    return Response(b"{}" if kind == "application/json" else b"", media_type=kind)


@app.post("/api/runs", status_code=201)
async def ingest(build: Build):
    ident = uuid4().hex
    try:
        payload = evidence(build)
    except (KeyError, AttributeError, TypeError):
        raise HTTPException(422, "Expected OTLP resourceSpans / scopeSpans / spans")
    with connect() as db:
        db.execute(
            "insert into runs(id,job,evidence) values(%s,%s,%s)", (ident, clean(build.job), Jsonb(payload))
        )
    return await analyze(ident)


@app.post("/api/runs/{ident}/analyze")
async def analyze(ident: str):
    with connect() as db:
        row = db.execute("select revision from runs where id=%s", (ident,)).fetchone()
        if not row:
            raise HTTPException(404, "Unknown run")
    try:
        finding = await investigate(ident)
    except KeyError:
        raise HTTPException(404, "Unknown run")
    except (httpx.HTTPError, ToolError, ValueError, TypeError):
        raise HTTPException(502, "Diagnosis unavailable. Check MCP and the local model, then retry.")
    with connect() as db:
        updated = db.execute(
            """update runs set result=%s, review='pending',reviewed=null,revision=revision+1
               where id=%s and revision=%s""",
            (Jsonb(finding), ident, row[0]),
        )
        if not updated.rowcount:
            raise HTTPException(409, "Evidence changed during analysis. Retry.")
    return {"id": ident, "result": finding}


@app.get("/api/runs")
def runs():
    with connect() as db:
        return [
            r[0]
            for r in db.execute("""
            select to_jsonb(runs)-'evidence' from runs order by created desc limit 50""")
        ]


@app.get("/api/runs/{ident}")
def detail(ident: str):
    try:
        return read(ident)
    except KeyError:
        raise HTTPException(404, "Unknown run")


@app.post("/api/runs/{ident}/{decision}")
def review(ident: str, decision: str, revision: int | None = None):
    if decision not in ("approved", "rejected"):
        raise HTTPException(400, "Unknown decision")
    with connect() as db:
        row = db.execute(
            """update runs set review=%s, reviewed=now()
             where id=%s and review='pending' and result->>'category'<>'unknown'
             and revision=coalesce(%s::bigint,revision)
             returning review""",
            (decision, ident, revision),
        ).fetchone()
        if not row:
            raise HTTPException(409, "No pending diagnosis")
    return {"review": decision}


@app.get("/api/runs/{ident}/handoff")
def handoff(ident: str):
    with connect() as db:
        row = db.execute(
            "select job,result,reviewed from runs where id=%s and review='approved'", (ident,)
        ).fetchone()
    if not row:
        raise HTTPException(403, "Reviewer approval required")
    return {"job": row[0], "approved_at": row[2], "next_step": row[1]["action"]}


if Path("web/dist").exists():
    app.mount("/", StaticFiles(directory="web/dist", html=True))
