import os
import re
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from psycopg.types.json import Jsonb
from diagnosis import connect, investigate, read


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


def evidence(build):
    spans = []
    for group in build.otlp.get("resourceSpans", []):
        for scope in group.get("scopeSpans", []):
            for span in scope.get("spans", []):
                status = span.get("status", {})
                spans.append(
                    {
                        "name": clean(str(span["name"]))[:160],
                        "message": clean(str(status.get("message", "")))[:400],
                        "failed": status.get("code") in [2, "STATUS_CODE_ERROR"],
                    }
                )
    return {"log": clean(build.log), "diff": clean(build.diff), "spans": spans[:500]}


@asynccontextmanager
async def lifespan(app):
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS runs (
            id text primary key, job text, evidence jsonb, result jsonb,
            created timestamptz default now(), review text default 'pending',
            reviewed timestamptz)""")
    yield


app = FastAPI(title="BuildTrace", lifespan=lifespan)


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
    try:
        finding = await investigate(ident)
    except KeyError:
        raise HTTPException(404, "Unknown run")
    except Exception:
        raise HTTPException(502, "Diagnosis unavailable. Check MCP and the local model, then retry.")
    with connect() as db:
        db.execute(
            "update runs set result=%s, review='pending',reviewed=null where id=%s", (Jsonb(finding), ident)
        )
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
def review(ident: str, decision: str):
    if decision not in ("approved", "rejected"):
        raise HTTPException(400, "Unknown decision")
    with connect() as db:
        row = db.execute(
            """update runs set review=%s, reviewed=now()
             where id=%s and review='pending' and result->>'category'<>'unknown'
             returning review""",
            (decision, ident),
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
