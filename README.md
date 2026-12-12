# Orchestrate — Are the Campaigns Working?

This repository stores the campaign planning agent and evaluator for HackerRank's December 2026 Orchestrate challenge. The public challenge data stays in the [official starter repository](https://github.com/interviewstreet/hackerrank-orchestrate-december26).

## Run it in GitHub Actions

1. In this repository, open **Settings → Secrets and variables → Actions → New repository secret**. Add the provider API key with the exact name `OPENAI_API_KEY`. The workflow reads it as a secret; it never prints or saves the key.
2. Open **Actions → Generate Orchestrate challenge files → Run workflow**.
3. Choose **5** for a small trial or **500** for all scored requests. The 500-request run makes many API calls and may incur provider charges.
4. Leave **semantic_review** off for the initial run. Turning it on adds an LLM evaluation pass and more API usage.
5. After the run finishes, download the `orchestrate-*-run` artifact. The full run includes `output.csv`, evaluation/usage reports, traces, and `code.zip`.

The workflow uses `gpt-4.1-mini` unless an `OPENAI_MODEL` Actions variable is configured under **Settings → Secrets and variables → Actions → Variables**. Confirm that your provider supports the selected model and uses the OpenAI-compatible API expected by the code.

## Run locally

Clone the official starter repository alongside this repository:

```powershell
git clone https://github.com/interviewstreet/hackerrank-orchestrate-december26.git ..\hackerrank-orchestrate-december26
$env:ORCHESTRATE_CHALLENGE_ROOT = (Resolve-Path ..\hackerrank-orchestrate-december26).Path
```

Python 3.10+:

```powershell
py -3 -m pip install -r code/requirements.txt
$env:OPENAI_API_KEY = "<set locally; never commit this value>"
$env:OPENAI_MODEL = "gpt-4.1-mini"
py -3 code/main.py
```

The agent reads requests and campaign evidence from the official data checkout and writes its generated `output.csv` there. It stores traces and evaluation reports in this repository's `code/` directory. Use `py -3 code/main.py --limit 5` for a small run; this creates a partial file, not a submission. Use `--resume` to continue an interrupted full run.

## Evaluate

Run mechanical checks with:

```powershell
py -3 code/evaluate.py
```

Add `--llm-judge` for an optional semantic review. That makes additional model calls. The evaluator checks output structure, budget reconciliation, eligibility, ad limits, comparisons, and evidence IDs; the LLM review checks recommendations against retrieved evidence.

## Connect Orchestrate MCP

The challenge's remote MCP endpoint is:

`https://www.hackerrank.com/community/orchestrate/mcp`

Add it to the coding assistant used with this repository, then authorize through HackerRank. The existing `opencode.json` is OpenCode configuration. For Codex, configure the remote MCP server in Codex MCP settings; browser sign-in is separate from MCP authorization.
