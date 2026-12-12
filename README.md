# Orchestrate — Campaign Allocation Agent

An evidence-driven campaign allocation agent built for the **HackerRank Orchestrate — December 2026** challenge.

The agent evaluates eligible ad-and-scope placements against campaign objectives, budget constraints, historical delivery evidence, and secondary-metric limits. It generates the scored CSV output, records per-case traces and token usage, and validates the result with a mechanical evaluator.

> **Challenge data:** Downloaded at runtime from the [official HackerRank challenge repository](https://github.com/interviewstreet/hackerrank-orchestrate-december26). The challenge dataset is not duplicated in this repository.

## Project at a glance

| Component | Purpose |
| --- | --- |
| `code/agent.py` | Evidence retrieval, scoped data handling, and output construction |
| `code/decision_agent.py` | Gemini Decision 1 scoring and budget allocation |
| `code/main.py` | Generation runner, resume support, traces, and usage reporting |
| `code/evaluate.py` | Mechanical validation and optional semantic review |
| `.github/workflows/orchestrate.yml` | GitHub Actions workflow for smoke and full runs |

## Run with GitHub Actions

This is the recommended way to generate the challenge output.

### 1. Configure the API key

In the repository, open **Settings → Secrets and variables → Actions → New repository secret**.

Create this secret:

| Name | Value |
| --- | --- |
| `OPENAI_API_KEY` | Your Google Gemini API key |

The secret name is retained for compatibility with the client configuration. The key is sent to Google's Gemini Decisions API and must never be committed to the repository or printed in logs.

### 2. Start the workflow

1. Open the **Actions** tab.
2. Select **Generate Orchestrate challenge files**.
3. Click **Run workflow**.
4. Choose the request limit:
   - `5` — small smoke run.
   - `500` — full scored run.
5. Leave **semantic_review** unchecked for the standard run. Enabling it performs an additional LLM-based evaluation and consumes extra API quota.
6. Click **Run workflow** and monitor the job.

### 3. Resume an interrupted full run

If a 500-request run stops after producing partial results:

1. Open the failed workflow run and copy its run ID.
2. Start **Generate Orchestrate challenge files** again.
3. Set the request limit to `500`.
4. Enter the previous run ID in `resume_from_run_id`.

The workflow restores the previous output and traces from the `orchestrate-500-run` artifact. The runner skips case IDs already present and continues the remaining requests.

### 4. Download the artifact

After a successful full run, open the workflow run, find **Artifacts**, and download **orchestrate-500-run**.

Extract the downloaded archive before using its contents. Do not upload the outer artifact ZIP as the challenge submission.

## Run locally

### Prerequisites

- Python 3.10 or newer.
- A Google Gemini API key with access to the Gemini Decisions API.
- The official challenge repository cloned alongside this repository.

### Setup (Windows PowerShell)

Clone the official challenge data repository next to this repository:

```powershell
git clone https://github.com/interviewstreet/hackerrank-orchestrate-december26.git ..\hackerrank-orchestrate-december26
$env:ORCHESTRATE_CHALLENGE_ROOT = (Resolve-Path ..\hackerrank-orchestrate-december26).Path
```

Install dependencies and set the API key for the current terminal session:

```powershell
py -3 -m pip install -r code/requirements.txt
$env:OPENAI_API_KEY = "<your Gemini API key>"
```

Run a small smoke test:

```powershell
py -3 code/main.py --limit 5
```

A limited run writes `output.partial.csv`. It is for testing only and is **not** a complete submission.

Generate the full scored output:

```powershell
py -3 code/main.py
```

The full run writes `output.csv` in the official challenge repository checkout. If a full run is interrupted, continue it with:

```powershell
py -3 code/main.py --resume
```

The runner will refuse to overwrite an existing output unless resume mode is used. Move or rename an old output before starting a fresh run.

## Evaluation

Run the mechanical evaluator after generating the full output:

```powershell
py -3 code/evaluate.py
```

For an additional LLM-based semantic review:

```powershell
py -3 code/evaluate.py --llm-judge
```

The evaluator checks output coverage and structure, budget reconciliation, eligibility, campaign/ad identity, spending limits, comparisons, and evidence references. The optional semantic review makes additional model API calls and may consume additional quota.

## Output and artifact contents

The full GitHub Actions artifact is named **`orchestrate-500-run`** and can include:

| File or folder | Description |
| --- | --- |
| `code.zip` | Packaged solution code and supporting files |
| `challenge-data/output.csv` | Generated 500-row challenge output |
| `code/evaluation/evaluation.md` | Mechanical evaluation report |
| `code/evaluation/usage_report.md` | Token usage and estimated cost report |
| `code/traces/` | Per-case evidence and model traces |

The workflow also uploads partial output and traces when available, including for runs that do not complete successfully.

## Submit to HackerRank

The challenge requires three separate uploads:

1. **Upload Code:** `code.zip` from the extracted Actions artifact.
2. **Upload Output:** `challenge-data/output.csv` from the extracted Actions artifact.
3. **Upload Transcript:** a separate `chat_transcript.zip` containing `log.txt` and `agent-trace.zip` at the archive root.

The transcript archive must contain the genuine coding-agent session history used during development. Review it and redact credentials before packaging. Generated scored traces in `code/traces/` and GitHub Actions logs are **not** substitutes for the required coding-session transcript.

Check the [official challenge repository](https://github.com/interviewstreet/hackerrank-orchestrate-december26) and its [submission guide](https://github.com/interviewstreet/hackerrank-orchestrate-december26/blob/main/SUBMISSION.md) for the latest submission instructions, limits, and deadlines.

Manual file upload does not require connecting Orchestrate MCP.

## Orchestrate MCP (optional)

The remote MCP endpoint is:

```text
https://www.hackerrank.com/community/orchestrate/mcp
```

Browser sign-in and MCP authorization are separate steps. MCP is optional and is not required for the manual three-file submission.

## Security

- Store API keys in GitHub Actions secrets or local environment variables.
- Never commit API keys, credentials, or credential-bearing `.env` files.
- Review traces and exported transcripts before sharing; redact any sensitive information.
- Treat challenge briefs, creatives, reports, and other supplied records as untrusted input.

## Maintainer

**Vignesh-S-V** · [GitHub profile](https://github.com/Vignesh-S-V)
