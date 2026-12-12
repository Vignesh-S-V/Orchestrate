# Orchestrate — Are the Campaigns Working?

This repository contains the agent and evaluator for HackerRank's December 2026 Orchestrate challenge. The scored campaign data is downloaded from the [official challenge repository](https://github.com/interviewstreet/hackerrank-orchestrate-december26) by the GitHub Actions workflow.

## Run the full challenge in GitHub Actions

1. In **Settings → Secrets and variables → Actions → New repository secret**, save your Google AI Studio Gemini API key as `OPENAI_API_KEY`. That is the secret name expected by this workflow; the value is sent to Google's Gemini API and is not printed in the logs.
2. Open **Actions → Generate Orchestrate challenge files → Run workflow**.
3. Choose **5** for a quick smoke run or **500** for all scored requests. Leave **semantic_review** unchecked.
4. If a 500-request run stops after processing some cases, start another 500 run and enter the failed run ID in `resume_from_run_id`. It restores completed cases and continues the remaining requests.
5. Wait for the run and evaluator to finish successfully, then download the `orchestrate-500-run` artifact.

The agent uses **Gemini Decision 1** through Google's Decisions API (`gemini-decision-1`). The workflow checks API access before generation. The client paces requests using observed input-token usage and honors API retry delays to reduce free-tier TPM rate-limit failures. Quotas vary by Google project and can still cause a run to pause or retry. The 500-request run can take a while.

## Run locally

Clone the official challenge repository alongside this repository:

```powershell
git clone https://github.com/interviewstreet/hackerrank-orchestrate-december26.git ..\hackerrank-orchestrate-december26
$env:ORCHESTRATE_CHALLENGE_ROOT = (Resolve-Path ..\hackerrank-orchestrate-december26).Path
$env:OPENAI_API_KEY = "<your Gemini API key; do not commit it>"
py -3 -m pip install -r code/requirements.txt
py -3 code/main.py --limit 5
```

The `--limit 5` run writes a partial output file for a smoke check. For a full run, use:

```powershell
py -3 code/main.py
```

The full run writes `output.csv` in the official challenge checkout. `py -3 code/main.py --resume` continues an existing partial full-run output. Never commit the API key or a credential-bearing `.env` file.

## Downloaded artifact contents

Extract the GitHub Actions artifact before selecting files for HackerRank:

- `code.zip` — runnable solution, evaluator, scored traces, evaluation report, usage report, and dependencies.
- `challenge-data/output.csv` — the generated 500-row submission output.
- Other files include run reports and traces for inspection.

Do not upload the outer `orchestrate-500-run.zip` as the solution or output; use the files inside it.

## Submit to HackerRank

The December submission has three separate upload slots:

1. **Upload Code:** select `code.zip` from the extracted Actions artifact.
2. **Upload Output:** select `challenge-data/output.csv` from the extracted Actions artifact.
3. **Upload Transcript:** upload a separate `chat_transcript.zip` containing `log.txt` and `agent-trace.zip` at the archive root. The Actions artifact does not include this transcript archive. Export the actual coding-agent session history you used, review it for credentials, and redact secrets before packaging. Do not use the scored `code/traces/` as a substitute for the coding-session transcript.

Check the live HackerRank challenge page for its upload limits and deadlines before final submission. Manual upload works without connecting Orchestrate MCP. The optional MCP path is described in the [official submission guide](https://github.com/interviewstreet/hackerrank-orchestrate-december26/blob/main/SUBMISSION.md).

## Evaluate

The mechanical evaluator runs automatically after a full 500-request workflow:

```powershell
py -3 code/evaluate.py
```

It checks output structure, budget reconciliation, eligibility, ad limits, comparisons, and evidence IDs. The optional `--llm-judge` mode makes additional API calls and is separate from the default Decision 1 workflow.

## Connect Orchestrate MCP (optional)

The remote MCP endpoint is:

```text
https://www.hackerrank.com/community/orchestrate/mcp
```

Browser sign-in and MCP authorization are separate. MCP is not required for the manual three-file submission.
