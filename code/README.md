# Campaign allocation agent

This project builds campaign budget recommendations for the HackerRank Orchestrate December 2026 challenge. It includes evidence retrieval, the LLM planner, and mechanical and optional semantic evaluation.

## Setup

Python 3.10 or newer is recommended. From the repository root:

```powershell
py -3 -m pip install -r code/requirements.txt
$env:OPENAI_API_KEY = "<set locally; never commit or paste the value>"
$env:OPENAI_MODEL = "gemini-decision-1"
```

The configured agent uses Gemini Decision 1 through the OpenAI-compatible Gemini API. Set `OPENAI_BASE_URL` to the Gemini endpoint required by your setup. In GitHub Actions, store the API key as the repository secret `OPENAI_API_KEY`. The key is read from the environment; never commit it or print it into logs.

If you copied this `code/` folder into another repository, clone the official challenge repo beside it and point the runner to that checkout:

```powershell
git clone https://github.com/interviewstreet/hackerrank-orchestrate-december26.git ..\hackerrank-orchestrate-december26
$env:ORCHESTRATE_CHALLENGE_ROOT = (Resolve-Path ..\hackerrank-orchestrate-december26).Path
```

The runner reads challenge data from that checkout and writes the scored `output.csv` there. It writes code and evaluation reports beside this README.

## Run

Generate recommendations for all scored requests:

```powershell
py -3 code/main.py
```

The run reads the marketing requests, campaign briefs, scoped SQLite reports, and selected local media. It records case traces in `code/traces/` and token usage in `code/evaluation/usage_report.md`. A failed run preserves completed rows; continue with:

```powershell
py -3 code/main.py --resume
```

For a small smoke run, use `py -3 code/main.py --limit 5`. This writes `output.partial.csv`, which is not a submission. Move aside any existing output before starting a fresh full run.

## Evaluate

Run mechanical validation and the optional semantic LLM review:

```powershell
py -3 code/evaluate.py --llm-judge
```

The evaluator checks row coverage, required JSON-array columns, budget reconciliation, scope eligibility, campaign/ad identity, spending caps, comparisons, and evidence IDs. The optional LLM judge reviews whether recommendations follow from the retrieved evidence, settled windows, brief, creative, comparison design, secondary limits, and cutoff. This second model pass uses additional API quota.

## Approach and limits

The planner retrieves only the request's scopes and deliveries, applies the request cutoff, keeps the latest report available at that cutoff, and marks later-settling reports as pending. It reads ad limits, completed comparison records, video segment metrics, creative copy, and selected local media. Model output can vary; the evaluator checks citations and hard constraints.

Set `OPENAI_INPUT_PRICE_PER_1M` and `OPENAI_OUTPUT_PRICE_PER_1M` to the provider's current prices if you want estimated cost reporting. Without prices, token totals are still recorded and cost is labeled unavailable.

## Submission

Follow the challenge `SUBMISSION.md` and `agent_trace_instructions.md`. Upload the solution code ZIP, generated `output.csv`, and transcript ZIP in their respective fields. The transcript ZIP must contain the required `log.txt` and genuine agent trace archive. Workflow logs or generated model traces are not substitutes for the required assistant session transcript. Never include API keys in code, logs, or archives.
