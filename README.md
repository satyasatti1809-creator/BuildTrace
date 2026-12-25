# BuildTrace

Trace a failed GitHub Actions job back to a specific log line. Inspect the source diff and failed OpenTelemetry spans, then approve or reject the diagnostic note. The app never executes a suggested command.

![BuildTrace reviewing a missing database relation](dashboard.png)

## Try a failure locally

Run `docker compose up --build` and open [localhost:8000](http://localhost:8000). Click **Load sample failure**, inspect line 5, then switch between **Spans** and **Diff**. Approve the handoff to export a JSON note. Running the analysis again clears the approval.

The sample and default rules run without a model, cloud account or GitHub token. The app stores evidence in a local PostgreSQL volume. Use synthetic or sanitized data. The service has no user authentication and should stay bound to loopback.

## A real failure to replay

Paste [this four-line excerpt](examples/compose-startup.log.txt) into **Import build**. In [LedgerReplay’s first CI run](https://github.com/satyasatti1809-creator/LedgerReplay/actions/runs/51838863536), curl reported a reset roughly 52 ms after Docker marked the app container started. The initial classifier missed this error. A regression test now requires the network diagnosis to cite line 3, rather than the generic exit status on line 4.

The log establishes a reset. The timing suggests a startup race. The [readiness check change](https://github.com/satyasatti1809-creator/LedgerReplay/commit/5972ffb) retries the read-only health probe on resets. This example is separate from the synthetic benchmark.

## Bring a real failed job

Install Python 3.12 and GitHub CLI, sign into a repository you can read, and create a Python environment. With the Compose app running, run these commands from the project root. Replace the repository and run ID with your own.

```sh
python -m pip install -r requirements.txt
python import_run.py owner/repository 123456 --otlp trace.json --diff change.patch
```

Both file arguments are optional. The importer reads failed logs with `gh run view --log-failed`. Citations refer to the numbered lines of that imported text. The web form also accepts pasted logs, a unified diff and OTLP JSON with resourceSpans, scopeSpans and spans. The API accepts up to 250,000 characters of logs and 50,000 of diff. It masks common token formats as a precaution. Review the input for sensitive data first.

## How evidence reaches a reviewer

1. FastAPI records immutable input evidence in PostgreSQL and assigns a random run ID.
2. The investigator calls the FastMCP tools `log_lines`, `failed_spans` and `source_diff` in process. Run `python diagnosis.py` with DATABASE_URL set to expose the same read-only tools over MCP stdio.
3. The default classifier prioritizes errors corroborated by failed spans and changed tokens. It discounts recovered warnings. The alternative local model uses structured output to choose one category and a line number. The app copies the quote from the log and rejects invalid references.
4. Reviewers can approve or reject a finding. The handoff endpoint returns HTTP 403 until approval. A person still has to act on the note.

### Optional local inference

With Ollama and a local model available, set `OLLAMA_URL` to the base URL reachable from the app, for example `http://host.docker.internal:11434` on Docker Desktop. Set `MODEL=qwen2.5:3b` and recreate the app. Model input is limited to the first 250 lines, 12 failing spans and 4,000 diff characters. Only point this at a trusted service. The host receives those excerpts.

## What the benchmark showed

The [40 synthetic cases](benchmark.py) cover eight failure categories, five examples each. Some insert recovered warnings before the real failure. All share a short, controlled log structure. No training split or real private builds were used.

| Method | Category correct | Correct category and exact line |
| --- | ---: | ---: |
| First matching error pattern | 19/40 | See baseline classification only |
| [Evidence rules](rules-results.json) | 33/40 | 33/40 |
| [Local Qwen 2.5 3B](model-results.json) | 27/40 | 27/40 |

The initial free-form JSON prompt yielded no accepted model diagnoses. Enforcing the category and line schema fixed the parsing problem. The model still trailed the rules on these short examples. The rules abstained seven times. A real evaluation should freeze a separate set of varied failures and have independent reviewers label the underlying causes and acceptable evidence lines.

Run `python benchmark.py` with OLLAMA_URL unset for rules, then repeat with the variable set for model results. Each run updates its JSON report. Model results may vary with model build and runtime.

## Development

- Set DATABASE_URL to an empty PostgreSQL database you control, e.g. `postgresql://localhost/buildtrace`. The app creates its table on startup.
- Run `python -m pytest -q` for the integration, review and invalid citation tests. The integration test adds a synthetic run. Use a disposable test database.
- From `web/`, use Node 22 and run `npm ci` and `npm run build`. From the root, run `uvicorn app:app`. [API docs](http://localhost:8000/docs) are available on the same port.
- Run `docker compose down` to stop the stack while preserving imported evidence.

The current implementation is a single-user debugging lab. The timeline preserves input order. A citation proves where the text came from, not that a diagnosis is correct.
