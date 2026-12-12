# Orchestrate — Are the Campaigns Working?

This repository stores the campaign planning agent and evaluator developed for HackerRank's December 2026 Orchestrate challenge. The public challenge data remains in the [official starter repository](https://github.com/interviewstreet/hackerrank-orchestrate-december26).

## Set up the challenge data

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

```powershell
py -3 code/evaluate.py --llm-judge
```

Mechanical checks cover output structure, budget reconciliation, eligibility, ad limits, comparisons, and evidence IDs. The optional LLM review checks the reasoning against retrieved evidence and incurs additional API usage. Set provider price environment variables to report estimated cost.

## Connect Orchestrate MCP

The challenge's remote MCP endpoint is:

`https://www.hackerrank.com/community/orchestrate/mcp`

Add it to the coding assistant used with this repository, then authorize it through HackerRank. The existing `opencode.json` is OpenCode configuration. For Codex, configure the remote MCP server in Codex MCP settings; authorization is separate from signing into HackerRank in a browser.

## Scope

This repository contains source and setup instructions. It does not contain an API key, generated 500-case predictions, or the official dataset. Configure an API key locally and review provider costs before a full generation or LLM evaluation run. Follow the official starter repository's `SUBMISSION.md` and `AGENTS.md` when preparing challenge files.
