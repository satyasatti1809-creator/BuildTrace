# How the real CI evaluation works

[Results by job](REAL.md) · [Reference labels](real-jobs.json) · [Predictions](real-predictions.json) · [Context audit](real-context.json)

**Question.** Given a failed GitHub Actions step, can BuildTrace identify the failure category and cite the diagnostic line? This compares the two log classifiers in [diagnosis.py](../diagnosis.py). It does not measure the MCP planner, spans, code diffs, reviewer decisions or remediation.

## Sample

- The collection script queried recent failed runs in 33 public projects, inspected up to the first 15 returned runs per project and kept up to five distinct commits per project. It used the first accessible failed job with a failed step for each selected run, taking the first failed step. Only the first page of jobs (up to 100) was searched. Missing or inaccessible logs, transient fetch failures and downloads above 8 MB could exclude jobs. The five jobs in the earlier excerpt study were excluded.
- **All 138 collected jobs** from 30 repositories were scored. Each has a distinct run, commit and normalized input hash. Some commits have the same underlying failure, including repeated toolchain and formatting issues. This is a convenience sample, not 138 independent root causes or an estimate for production systems.
- The [reference commit](https://github.com/satyasatti1809-creator/BuildTrace/commit/c7ad27c7caa648f8c1b2008d6b9bc7bb9b1f91b8) records the labels before inference. An AI assistant reviewed diagnostics from the job logs and assigned one category, a short rationale and one reference line per case. These judgments have no independent human adjudication. A maintainer can challenge a label using the linked job and case number.
- Reference labels describe the apparent cause of the failing step. For example, a missing dependency counts as dependency, a failing snapshot as assertion and an explicit expired deadline as timeout. Formatting checks, upstream workflow gates, unclear exits and runtime exceptions outside the taxonomy count as unknown. For unknown cases the line anchors the rationale only.
- The 73 supported jobs span six categories. There are no database or memory cases and just one network case. The 65 unknown cases matter because confidently assigning them a cause could mislead a reviewer.

## Inputs and limits

The [extractor](../ci_steps.py) takes lines within the step's inclusive UTC start and end seconds, strips timestamps, ANSI controls, surrounding whitespace and blank lines, then applies the application's redaction function. Subsecond boundaries can include neighboring output. Line numbers refer to this normalized text. The runner passes only numbered lines to each classifier. It never executes job output or includes the job name, expected category or reference in the prompt.

Rules scan the whole input. Qwen uses the existing recovery filter, then at most the first 50 and last 200 candidates when more than 250 remain, with 480 characters per line. Ollama can further truncate the prompt. The [context audit](real-context.json) records whether the reference was in the candidate list and the original token count for each truncation warning in this run. A null token count means no warning was logged. Inclusion in the candidate list does not guarantee the model saw the diagnostic.

Twenty steps exceed the web API's 250,000-character input limit. We used the Python classifier directly for every step and report the within-limit subset separately. The 138 inputs range up to 23,745 lines. A classifier success on an oversized input does not demonstrate successful web ingestion.

Ollama 0.40.22 ran Qwen 2.5 3B locally with a 4,096-token context, temperature 0, seed 1701 and a 64-token generation cap. The dedicated server logged 138 successful requests and 84 prompt truncation warnings, each reducing the prompt to 2,050 tokens. We matched the warnings to sequential requests. Repeating inference on another system can produce different truncation behavior.

## Scoring

1. **Supported category accuracy** counts correct categories out of 73. An abstention is a miss.
2. **Strict evidence accuracy** requires both category and selected line to match on the same 73 cases. Another relevant citation on a different line still scores zero.
3. **Correct abstentions** count unknown outputs among the 65 unsupported or inconclusive cases.
4. **Overall agreement** counts correct categories and correct abstentions together. Always returning unknown would score 65/138 overall and 0/73 supported.

## Recheck or rerun

Install the project requirements and run these commands from the repository root. Offline scoring requires neither a model nor GitHub access.

```sh
python score_real.py
python -m pytest -q test_real_jobs.py
```

For a fresh run, use GitHub CLI with access to public Actions logs and Ollama with the model digest recorded in [the report](real-predictions.json). Use a trusted local endpoint. Start from the benchmark revision if classifier behavior has changed.

```sh
export OLLAMA_URL=http://127.0.0.1:11434
export MODEL=qwen2.5:3b
python real_jobs.py --output replay.json
python score_real.py replay.json
```

Or supply a private directory of raw GitHub job logs named `<job-id>.txt` with `--logs PATH`. The runner checks each normalized input against its frozen SHA-256 and stops on missing or changed input. Rerunning resumes a partial output if the dataset, classifier and model metadata match. Model output may vary with runtime and context settings.

Raw third-party logs can contain identifiers, source code and secrets. This repository publishes provenance, fingerprints, brief rationales and predictions. It does not redistribute whole logs. Once GitHub expires logs, independent inference requires a matching local copy. Offline rescoring of saved predictions remains available.
