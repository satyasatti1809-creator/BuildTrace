# Second public CI evaluation

[Results for all 120 jobs](FRESH.md) · [Frozen references](fresh-jobs.json) · [Four predictions per job](fresh-predictions.json)

## What changed

The [classifier revision](https://github.com/satyasatti1809-creator/BuildTrace/commit/a64ca4d) was committed before inspecting the new diagnostics. The [references](https://github.com/satyasatti1809-creator/BuildTrace/commit/9d8791e) were committed before scoring. The earlier 138-job benchmark informed development, so the comparison uses all four methods on the same new inputs.

1. **Previous rules** scan the log using the original patterns and scores.
2. **Previous Qwen** uses the original classifier, including the first 50 and last 200 candidate lines on long inputs. Ollama can truncate the prompt further.
3. **Ranked** scans up to 1,600 characters on each line, preserving source positions. Explicit diagnostics receive extra weight. Commands, recovered attempts and warning summaries are filtered or discounted. The classifier abstains on weak or closely competing causes.
4. **Ranked + Qwen** follows the same path until competing categories remain. Only then can the model break a tie, using up to six 150-character excerpts. An answer must match a candidate category and its original line. Unsupported answers result in abstention. The final quote comes from the original log.

The new classifier is primarily deterministic. A model-enabled deployment can also plan read-only tool calls. These measurements exercise log classification alone. They exclude evidence collected through MCP, human review and remediation.

## How jobs were selected

We queried public GitHub Actions failures from the same project pool, skipping the first 17 recent failed runs per repository and inspecting up to 15 older entries. We requested at most six distinct commits per project, using the first accessible failed job and its first failed step. Download failures, expired logs and responses over 8 MB could remove candidates. The sample takes the first 120 eligible jobs in project and run order. Fresh means previously unscored, not necessarily newer in calendar time.

The job list covers 24 repositories. The checks reject duplicate runs, commit IDs and normalized input hashes within this sample and against the original 138. Run IDs from the five-job pilot are excluded as well. Three duplicate or overlapping inputs were skipped. Several commits share similar errors, including repeated timeout and workflow checks. These 120 jobs are not independent incidents.

An AI assistant assigned one category and a reference line after reviewing diagnostics, without independent human adjudication. Of 120 labels, 66 represent supported failure classes. The other 54 include policy gates, unrelated runtime errors and inconclusive output. Their reference lines explain the abstention and do not count toward exact-line scoring. Some steps admit multiple interpretations or multiple useful citations. Database and memory failures are absent. Only one permissions failure is represented.

We used the [original normalization procedure](METHOD.md) and additionally masked common command-line credential options. Both old and new classifiers saw the same normalized step. Timestamps are inclusive to the second, so adjacent steps may contribute lines. Nine inputs exceed the API character limit. The report shows the within-limit subset separately.

## Read the scores

- Overall agreement counts correct supported labels plus correct abstentions across all jobs. An always-unknown classifier would score 54/120.
- Supported accuracy counts correct labels out of 66, with declines counted as misses. Strict citation credit requires the category and the one chosen line to match together.
- Correct declines count abstentions among the 54 unsupported or unclear jobs. An incorrect assertion of a cause counts as a false positive.

## Reproduce

Install the repository requirements. Recalculate the report offline with `python score_fresh.py` and run `python -m pytest -q test_fresh.py`. CI checks the saved predictions and the exact Markdown result table.

To repeat inference, use a trusted local Ollama server with the model digest in the report and GitHub CLI access to Actions logs.

```sh
export OLLAMA_URL=http://127.0.0.1:11434
export MODEL=qwen2.5:3b
python fresh_eval.py --output replay.json
python score_fresh.py replay.json
```

Use `--logs PATH` to read local files named `<job-id>.txt` instead. Input fingerprints must match. Public logs may expire. Raw logs stay out of version control because they may include sensitive data. Model results can vary by runtime and context settings.
