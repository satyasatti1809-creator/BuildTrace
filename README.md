# BuildTrace

Trace a failed GitHub Actions job back to a specific log line. Inspect the source diff and failed OpenTelemetry spans, then approve or reject the diagnostic note. The app never executes a suggested command.

**120 fresh failed jobs from 24 repositories** · The new default scans the full log for diagnostic evidence and declines weak or conflicting matches. It agreed with 97 of 120 reference labels, up from 70 for the previous rules on the same inputs. [Every job and prediction](evaluation/FRESH.md) · [Method and replay](evaluation/FRESH-METHOD.md)

| Fresh CI comparison | Old rules | Old Qwen | Ranked (default) | Ranked + Qwen |
| --- | ---: | ---: | ---: | ---: |
| Overall agreement including correct abstentions | 58.3% | 30.8% | **80.8%** | 79.2% |
| Correct category on 66 supported failures | 26 | 27 | **45** | **45** |
| Correct category and exact line | 17 | 8 | **33** | **33** |
| Correctly declined out of 54 unclear or unsupported cases | 44 | 10 | **52** | 50 |

The default caught 27/29 assertion failures but only 1/7 compiler failures. Qwen identified all seven compiler failures in the old pipeline. The new tie-breaker ran twice and misclassified both runner shutdowns as assertions (cases 78 and 80). It remains optional.

These results measure log classification against AI-assigned references frozen before scoring. Similar errors recur across commits. The [earlier 138-job study](evaluation/REAL.md) informed development. The [synthetic evaluation](#synthetic-benchmark) is separate.

![Default rules identify the database error, then a reviewer checks spans and the diff before approving the note](walkthrough.gif)

[Still image](dashboard.png) · [Architecture](#how-evidence-reaches-a-reviewer) · [Evaluation](#what-the-benchmark-showed) · [MIT](LICENSE)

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

```mermaid
flowchart LR
    GH[GitHub Actions logs and diff] --> API[FastAPI]
    SDK[OTLP exporter] --> API
    API --> DB[(PostgreSQL)]
    DB --> T[FastMCP tools]
    T <-->|Read evidence| I[Investigator]
    I --> UI[React review]
    UI -->|Approval| H[Diagnostic handoff]
```

1. FastAPI stores the job and sanitized evidence in PostgreSQL. A run ID links later traces to that job.
2. The investigator reads `log_lines`. In model mode, Qwen can request `failed_spans`, request `source_diff` or finish. It sees up to six ranked log excerpts and reconsiders after each tool result. Only available sources can be selected, each at most once. The rules path reads all available sources. The UI shows the actual calls. Run `python diagnosis.py` with DATABASE_URL set to expose the same read-only FastMCP tools over stdio.
3. The default classifier prioritizes errors corroborated by failed spans and changed tokens. It discounts recovered warnings. In model mode Qwen can break a tie between strongly supported causes. The app copies the quote from the log and rejects invalid references.
4. Reviewers can approve or reject a finding. The handoff endpoint returns HTTP 403 until approval. A person still has to act on the note.

### Send a live trace

Load the sample, open **Spans → Connect an OTLP exporter**, then copy the run ID. In a Python environment on the host, run the [SDK example](examples/export_span.py) with that ID.

```sh
pip install opentelemetry-sdk opentelemetry-exporter-otlp-proto-http
python examples/export_span.py RUN_ID
```

Refresh the UI, inspect the new billing query span and click **Analyze again**. The receiver accepts uncompressed OTLP/HTTP protobuf or JSON at `POST /v1/traces` with the `X-BuildTrace-Run-ID` header. It retains span IDs, names and status summaries, up to 500 spans per run and 1 MiB per request. Newly received spans invalidate the old finding and its approval. Replaying the same live trace and span IDs preserves both. The endpoint is intended for trusted local use.

### Optional local inference

With Ollama and a local model available, set `OLLAMA_URL` to the base URL reachable from the app, for example `http://host.docker.internal:11434` on Docker Desktop. Set `MODEL=qwen2.5:3b` and recreate the app. The planner receives up to six 130-character log excerpts, up to three short span messages and up to 400 diff characters. The classifier asks Qwen to resolve competing signals with up to six 150-character excerpts. Only point this at a trusted service. The host receives those excerpts.

## What the benchmark showed

### Original classifiers on 138 failed steps

Qwen identified 14 of 16 dependency failures, while rules missed all 16. Rules identified all seven timeouts, while Qwen identified one. In [this pytest job](https://github.com/pytest-dev/pytest/actions/runs/51093775783/job/157770910068) both identified a timeout. Qwen cited line 52, one line before the diagnostic on line 53. Only the rules earned strict citation credit.

The bigger issue was overconfidence. Qwen assigned a category to 51 of 65 unsupported or unclear jobs. A reviewer should check the evidence before using a suggestion. The current default uses ranked evidence and requires no model.

The existing line filter omitted the reference from 12 of 73 supported inputs. Ollama also truncated 84 of 138 prompts. Among supported jobs, Qwen matched 15/55 categories with truncation and 16/18 without. The groups differ in length and content, so this comparison cannot isolate the effect of truncation.

The evaluation calls the classifier directly. Twenty logs exceeded the web upload limit. Within the limit, Qwen classified 29/60 supported cases correctly and rules classified 17/60. The [full report](evaluation/REAL.md) includes every miss. The [reproduction notes](evaluation/METHOD.md) explain the label choices, repeated failure patterns and how to rescore offline.

### Synthetic benchmark

The [earlier Qwen classifier](diagnosis.py) defines the eight categories in the prompt, distinguishes root causes from secondary failures and constrains citations to original line numbers that were actually sent to the model. The local model chooses the category. There is no rules-based fallback or model fine-tuning in these scores.

| Method | Category correct | Correct category and exact line |
| --- | ---: | ---: |
| [First matching pattern](evaluation/first.json) | 50/160 | 43/160 |
| [Evidence rules](evaluation/rules.json) | 86/160 | 81/160 |
| [Original Qwen pipeline](evaluation/original.json) | 126/160 (78.75%) | 121/160 (75.63%) |
| [Revised Qwen pipeline](evaluation/model.json) | **156/160 (97.5%)** | **147/160 (91.88%)** |

The category score rose **18.75 percentage points** on identical inputs with the same model digest. The revision corrected 34 prior errors and introduced four new ones. Two assertion failures and two timeouts were mislabeled. Another nine cases got the category right but cited a different line. For example, [case 80](evaluation/cases.json) describes a read timeout that the model classified as a network failure.

### Public CI excerpts

These [five short excerpts](evaluation/public-jobs.json) come from failed GitHub Actions jobs. Each source URL links to its job. Timestamps, unrelated output and a fork name were removed, and some lines were shortened. The labels were set before running either classifier. A missing workflow artifact and a coverage workflow configuration error fall outside the eight supported categories, so their expected answer is **unknown**.

| Job | Expected | Rules | Qwen 2.5 3B |
| --- | --- | --- | --- |
| pytest | Assertion, line 1 | Assertion, line 1 | Compile, line 1 |
| Pydantic | Unknown | Unknown | Unknown |
| FastAPI | Unknown | Unknown | Assertion, line 2 |
| Flask | Compile, line 1 | Unknown | Compile, line 1 |
| Vite | Timeout, line 2 | Timeout, line 2 | Timeout, line 3 |

Counting correct abstentions, rules matched 4/5 categories and Qwen matched 3/5. Of the three cases with an expected line, rules matched both category and line twice and Qwen once. This small, curated sample illustrates errors that the synthetic suite misses. Neither suite measures the planner or full-job performance. [Saved predictions](evaluation/public-predictions.json) · [Replay script](public_jobs.py)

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
python public_jobs.py
python -c "import pathlib,subprocess; pathlib.Path('original_diagnosis.py').write_bytes(subprocess.check_output(['git','show','a0a92a5:diagnosis.py']))"
python evaluate.py original
python -m pytest -q test_evaluation.py
```

For the synthetic suite, each engine writes a report with per-case predictions and the SHA-256 of the input file. Model reports also record the Ollama version and model digest. CI replays the two deterministic classifiers and recomputes all four scores from saved predictions. Live inference ran locally and may vary with runtime and model versions.

## Development

- Set DATABASE_URL to an empty PostgreSQL database you control, e.g. `postgresql://localhost/buildtrace`. The app creates its table on startup.
- Run `python -m pytest -q` for the integration, review and invalid citation tests. The integration test adds a synthetic run. Use a disposable test database.
- From `web/`, use Node 22 and run `npm ci` and `npm run build`. From the root, run `uvicorn app:app`. [API docs](http://localhost:8000/docs) are available on the same port.
- Run `docker compose down` to stop the stack while preserving imported evidence.

The current implementation is a single-user debugging lab. The timeline preserves input order. A citation proves where the text came from, not that a diagnosis is correct.
