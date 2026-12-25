# BuildTrace

Trace a failed GitHub Actions job back to a specific log line. Inspect the source diff and failed OpenTelemetry spans, then approve or reject the diagnostic note. The app never executes a suggested command.

**Local model evaluation** · Qwen 2.5 3B identified **156/160 failure categories (97.5%)** and returned the **correct category and exact source line in 147/160 cases (91.9%)** on a synthetic CI dataset. [Inspect the cases](evaluation/cases.json) · [Review the predictions](evaluation/model.json)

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

With Ollama and a local model available, set `OLLAMA_URL` to the base URL reachable from the app, for example `http://host.docker.internal:11434` on Docker Desktop. Set `MODEL=qwen2.5:3b` and recreate the app. The app filters blank lines and explicitly recovered attempts. For long logs it sends the first 50 and last 200 remaining lines, up to 480 characters per line, plus up to 12 failing spans and 4,000 diff characters. Only point this at a trusted service. The host receives those excerpts.

## What the benchmark showed

The [revised classifier](diagnosis.py) defines the eight categories in the prompt, distinguishes root causes from secondary failures and constrains citations to original line numbers that were actually sent to the model. The local model chooses the category. There is no rules-based fallback or model fine-tuning in these scores.

| Method | Category correct | Correct category and exact line |
| --- | ---: | ---: |
| [First matching pattern](evaluation/first.json) | 50/160 | 43/160 |
| [Evidence rules](evaluation/rules.json) | 86/160 | 81/160 |
| [Original Qwen pipeline](evaluation/original.json) | 126/160 (78.75%) | 121/160 (75.63%) |
| [Revised Qwen pipeline](evaluation/model.json) | **156/160 (97.5%)** | **147/160 (91.88%)** |

The category score rose **18.75 percentage points** on identical inputs with the same model digest. The revision corrected 34 prior errors and introduced four new ones. Two assertion failures and two timeouts were mislabeled. Another nine cases got the category right but cited a different line. For example, [case 80](evaluation/cases.json) describes a read timeout that the model classified as a network failure.

### Dataset and limitations

The original 40 short cases served as development examples. The [old](model-results.json) and [revised](dev-results.json) pipelines scored 27/40 and 37/40 there. Those scores are separate from the larger evaluation.

The [160 synthetic fixtures](evaluation/cases.json) use 20 distinct error messages for each category. A fixed seed varies line positions, recovered warnings, log prefixes and downstream errors. The dataset was frozen before running either pipeline on it. Labels come from the [scenario definitions](evaluation/signatures.json). Only the numbered log is passed to inference. Evaluation includes all cases, counting abstentions as misses.

These are short, constructed examples. They share vocabulary with the category descriptions, include one intended root cause per case, and contain no real repository diffs or spans. Production accuracy remains unknown. The next validation step is a separate set of real builds with independent reviewer labels, including ambiguous and multi-failure logs.

### Reproduce the comparison

With the Python requirements installed, run the following in a full Git checkout with Ollama running locally and `qwen2.5:3b` installed. The original pipeline is imported from the exact pre-change revision. Clear OLLAMA_URL for normal offline API tests.

```sh
python evaluate.py first
python evaluate.py rules
export OLLAMA_URL=http://127.0.0.1:11434
export MODEL=qwen2.5:3b
python evaluate.py model
python -c "import pathlib,subprocess; pathlib.Path('original_diagnosis.py').write_bytes(subprocess.check_output(['git','show','a0a92a5:diagnosis.py']))"
python evaluate.py original
python -m pytest -q test_evaluation.py
```

Each engine writes a report with per-case predictions and the SHA-256 of the input file. Model reports also record the Ollama version and model digest. CI replays the two deterministic classifiers and recomputes all four scores from saved predictions. Live inference ran locally and may vary with runtime and model versions.

## Development

- Set DATABASE_URL to an empty PostgreSQL database you control, e.g. `postgresql://localhost/buildtrace`. The app creates its table on startup.
- Run `python -m pytest -q` for the integration, review and invalid citation tests. The integration test adds a synthetic run. Use a disposable test database.
- From `web/`, use Node 22 and run `npm ci` and `npm run build`. From the root, run `uvicorn app:app`. [API docs](http://localhost:8000/docs) are available on the same port.
- Run `docker compose down` to stop the stack while preserving imported evidence.

The current implementation is a single-user debugging lab. The timeline preserves input order. A citation proves where the text came from, not that a diagnosis is correct.
