# Campaign allocation agent

This folder contains the evidence retrieval layer, LLM planner, and evaluator for the December Orchestrate challenge.

## Setup

Python 3.10 or newer is recommended. From the repository root:

```powershell
py -3 -m pip install -r code/requirements.txt
$env:OPENAI_API_KEY = "<set locally; do not commit or paste it into chat>"
$env:OPENAI_MODEL = "gpt-4.1-mini"
```

The model client accepts an OpenAI-compatible endpoint. Set `OPENAI_BASE_URL` if you use a different provider. The API key is read only from the environment and is never written to output, traces, or logs. Image files are resized with Pillow. `imageio-ffmpeg` extracts still frames from local MP4 creatives; performance segment records remain available as timestamped evidence.

If you copied this `code/` folder into another GitHub repository, clone the official challenge repo beside that repository and point the runner to it:

```powershell
git clone https://github.com/interviewstreet/hackerrank-orchestrate-december26.git ..\hackerrank-orchestrate-december26
$env:ORCHESTRATE_CHALLENGE_ROOT = (Resolve-Path ..\hackerrank-orchestrate-december26).Path
```

The runner reads the challenge data and writes `output.csv` in that challenge checkout. It writes code and evaluation reports beside this README.

## Run

Generate one plan per scored request:

```powershell
py -3 code/main.py
```

The run reads `dataset/marketing_requests.csv`, campaign briefs, the scoped SQLite reports, and selected local media. It writes the model-generated plans to root `output.csv`, records per-case retrieval/model traces in `code/traces/`, and records token usage in `code/evaluation/usage_report.md`. A failed run preserves the rows already generated so `python code/main.py --resume` can continue. Move aside an existing output before starting a fresh run.

For a smaller generated run, use `py -3 code/main.py --limit 5`; this writes `output.partial.csv`, which is not a submission. The published sample request and plan CSVs are loaded for format/evaluator reference, not copied into scored predictions.

## Evaluate

Run mechanical validation and a semantic LLM review for every scored case:

```powershell
py -3 code/evaluate.py --llm-judge
```

The evaluator checks row coverage, exact JSON-array columns, budget reconciliation, case-scope eligibility, campaign ad identity, known spending caps, comparisons, and evidence IDs. The optional LLM judge reviews whether the recommendation follows from retrieved performance, settled windows, the brief, creative content, comparison design, secondary limits, and the cutoff. It writes one verdict per scored case to `code/evaluation/evaluation.md` and updates the combined usage report. This second model pass incurs additional API usage.

## Approach and limits

The planner retrieves only the request's scopes and deliveries, filters historical reports to `as_of`, keeps the latest report available at the cutoff, and marks reports with later settle dates as pending. It reads ad limits, completed comparison records, video segment metrics, creative copy, and selected local media. The model returns the eight columns required by the challenge; the evaluator checks its citations and hard constraints.

The planner uses an OpenAI-compatible chat-completions API. Model output can vary. Set `OPENAI_INPUT_PRICE_PER_1M` and `OPENAI_OUTPUT_PRICE_PER_1M` to the chosen provider's current per-million input/output prices for an estimated cost report. If prices are absent, token totals are still recorded and cost is labeled unavailable rather than guessed. Confirm provider pricing before a full scored run.

Before upload, follow the repository's `SUBMISSION.md` and `agent_trace_instructions.md`. Keep `log.txt`, generated `output.csv`, transcript archives, and submission archives out of version control.

