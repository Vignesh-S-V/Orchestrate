"""Generate challenge plans from the scored request CSV."""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from agent import OUTPUT_FIELDS, ROOT, EvidenceStore, plan_to_row
from decision_agent import DecisionClient as OpenAICompatibleClient


TRACE_DIR = Path(__file__).resolve().parent / "traces"


def _price(name: str) -> float | None:
    value = os.getenv(name)
    return float(value) if value not in (None, "") else None


def _write_usage(path: Path, usage: dict, processed: int, expected: int) -> None:
    usage["average_tokens_per_request"] = round(usage["total_tokens"] / processed, 2) if processed else None
    if usage["estimated_cost_usd"] is not None and processed:
        usage["estimated_cost_per_request_usd"] = round(usage["estimated_cost_usd"] / processed, 6)
    status = "complete" if processed == expected else "partial"
    cost = "unavailable (set OPENAI_INPUT_PRICE_PER_1M and OPENAI_OUTPUT_PRICE_PER_1M)" if usage["estimated_cost_usd"] is None else f"${usage['estimated_cost_usd']:.6f}"
    lines = [
        "# Full-run token usage and cost report",
        "",
        f"Run status: {status} ({processed} of {expected} requests).",
        f"Provider: {usage['provider']}",
        f"Model: {usage['model']}",
        f"Model calls: {usage['calls']}",
        f"Input tokens: {usage['input_tokens']}",
        f"Output tokens: {usage['output_tokens']}",
        f"Total tokens: {usage['total_tokens']}",
        f"Average tokens per processed request: {usage['average_tokens_per_request']}",
        f"Estimated total cost: {cost}",
        f"Estimated cost per processed request: {usage['estimated_cost_per_request_usd'] if usage['estimated_cost_per_request_usd'] is not None else 'unavailable'}",
        "",
        "Token usage is read from API responses. Cost is estimated only when both input and output per-million prices are configured.",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def _usage_for_cases(case_ids: set[str], model: str | None) -> dict:
    totals = {"calls": 0, "input_tokens": 0, "output_tokens": 0}
    for case_id in case_ids:
        trace_path = TRACE_DIR / f"{case_id}.json"
        if not trace_path.exists():
            continue
        trace = json.loads(trace_path.read_text(encoding="utf-8"))
        totals["calls"] += 1
        totals["input_tokens"] += int(trace.get("usage", {}).get("prompt_tokens", 0))
        totals["output_tokens"] += int(trace.get("usage", {}).get("completion_tokens", 0))
    totals["total_tokens"] = totals["input_tokens"] + totals["output_tokens"]
    totals["provider"] = os.getenv("LLM_PROVIDER", "OpenAI-compatible")
    totals["model"] = model or os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    price_in, price_out = _price("OPENAI_INPUT_PRICE_PER_1M"), _price("OPENAI_OUTPUT_PRICE_PER_1M")
    totals["estimated_cost_usd"] = None if price_in is None or price_out is None else totals["input_tokens"] * price_in / 1_000_000 + totals["output_tokens"] * price_out / 1_000_000
    totals["estimated_cost_per_request_usd"] = None
    totals["price_input_per_1m_usd"] = price_in
    totals["price_output_per_1m_usd"] = price_out
    return totals


def run(limit: int | None, output_path: Path, resume: bool) -> None:
    store = EvidenceStore(ROOT)
    requests = store.requests
    selected = requests[:limit] if limit else requests
    processed_ids: set[str] = set()
    if output_path.exists():
        if not resume:
            raise FileExistsError(f"{output_path} already exists; move it aside or pass --resume to continue generated results.")
        with output_path.open("r", encoding="utf-8-sig", newline="") as handle:
            processed_ids = {row["case_id"] for row in csv.DictReader(handle) if row.get("case_id")}
    output_path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not output_path.exists() or output_path.stat().st_size == 0
    TRACE_DIR.mkdir(parents=True, exist_ok=True)
    remaining = [request for request in selected if request["case_id"] not in processed_ids]
    client = OpenAICompatibleClient() if remaining else None
    mode = "a" if not write_header else "w"
    with output_path.open(mode, encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS, lineterminator="\n")
        if write_header:
            writer.writeheader()
        for index, request in enumerate(remaining, start=1):
            evidence = store.retrieve(request)
            assert client is not None
            plan, raw, tokens = client.plan(evidence)
            row = plan_to_row(plan)
            writer.writerow(row)
            handle.flush()
            trace = {
                "case_id": request["case_id"],
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "tool_trace": evidence.tool_trace,
                "evidence_packet": evidence.packet,
                "visual_inputs": [item["label"] for item in evidence.visuals],
                "model": client.model,
                "usage": tokens,
                "raw_model_output": raw,
                "output": row,
            }
            (TRACE_DIR / f"{request['case_id']}.json").write_text(json.dumps(trace, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            print(f"[{index}/{len(remaining)}] wrote {request['case_id']}", flush=True)
    processed_ids.update(request["case_id"] for request in remaining)
    total_processed = len(processed_ids)
    usage = _usage_for_cases(processed_ids, client.model if client else None)
    report_name = "usage_report.md" if total_processed == len(requests) else "usage_report.partial.md"
    _write_usage(Path(__file__).resolve().parent / "evaluation" / report_name, usage, total_processed, len(requests))
    if total_processed == len(requests):
        print(f"Generated {output_path} with {total_processed} requests.")
    else:
        print(f"Generated {output_path} with {total_processed}/{len(requests)} requests. This is not a full submission.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, help="Generate only the first N scored requests (for a smoke run).")
    parser.add_argument("--output", type=Path, help="Output CSV path; defaults to output.csv for full runs and output.partial.csv with --limit.")
    parser.add_argument("--resume", action="store_true", help="Continue an existing generated output CSV, skipping case IDs already present.")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    if args.limit and not args.output:
        output = ROOT / "output.partial.csv"
    else:
        output = args.output or ROOT / "output.csv"
    try:
        run(args.limit, output.resolve(), args.resume)
    except Exception as exc:
        print(f"Run stopped: {exc}", file=sys.stderr)
        raise


if __name__ == "__main__":
    main()

