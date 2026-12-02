#!/usr/bin/env python3
"""Inspect captured MCP JSON-RPC 2.0 sessions without exposing payloads."""
from __future__ import annotations
import argparse
import json
from collections import Counter
from datetime import datetime

def _key(value):
    return type(value).__name__ + ":" + json.dumps(value, sort_keys=True, ensure_ascii=False)

def _timestamp(value):
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
        except ValueError:
            return None
    return None

def analyze(lines):
    pending, calls, malformed = {}, [], []
    notifications = orphan_responses = duplicate_ids = 0
    for line_no, raw in enumerate(lines, 1):
        if not raw.strip():
            continue
        try:
            message = json.loads(raw)
        except json.JSONDecodeError as exc:
            malformed.append({"line": line_no, "reason": f"invalid JSON at column {exc.colno}"})
            continue
        if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
            malformed.append({"line": line_no, "reason": "expected a JSON-RPC 2.0 object"})
            continue
        has_method, has_id = isinstance(message.get("method"), str), "id" in message
        stamp = _timestamp(message.get("timestamp", message.get("time", message.get("ts"))))
        if has_method and has_id:
            key = _key(message["id"])
            if key in pending:
                duplicate_ids += 1
                malformed.append({"line": line_no, "reason": "request reused an outstanding id"})
            pending[key] = {"id": message["id"], "method": message["method"], "timestamp": stamp, "line": line_no}
        elif has_method:
            notifications += 1
        elif has_id:
            request = pending.pop(_key(message["id"]), None)
            if request is None:
                orphan_responses += 1
                continue
            latency = None
            if request["timestamp"] is not None and stamp is not None:
                latency = round(max(0.0, stamp-request["timestamp"])*1000, 3)
            calls.append({"id": message["id"], "method": request["method"], "error": "error" in message,
                          "latency_ms": latency, "request_line": request["line"], "response_line": line_no})
        else:
            malformed.append({"line": line_no, "reason": "message has neither method nor response id"})
    counts = Counter(call["method"] for call in calls)
    timed = [call["latency_ms"] for call in calls if call["latency_ms"] is not None]
    errors = sum(call["error"] for call in calls)
    return {
        "requests_completed": len(calls), "notifications": notifications, "rpc_errors": errors,
        "orphan_responses": orphan_responses, "unfinished_requests": len(pending), "duplicate_ids": duplicate_ids,
        "malformed_messages": malformed, "methods": dict(sorted(counts.items())),
        "latency_ms": {"samples": len(timed), "average": round(sum(timed)/len(timed), 3) if timed else None,
                       "maximum": max(timed) if timed else None},
        "calls": calls
    }

def main(argv=None):
    parser = argparse.ArgumentParser(description="Summarize a newline-delimited MCP JSON-RPC 2.0 capture.")
    parser.add_argument("capture", help="UTF-8 JSONL capture file")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    parser.add_argument("--strict", action="store_true", help="exit 1 when protocol or pairing issues are found")
    args = parser.parse_args(argv)
    try:
        with open(args.capture, encoding="utf-8", errors="replace") as stream:
            report = analyze(stream)
    except OSError as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        for label, key in [("Completed requests", "requests_completed"), ("Notifications", "notifications"),
                           ("RPC errors", "rpc_errors"), ("Orphan responses", "orphan_responses"),
                           ("Unfinished requests", "unfinished_requests")]:
            print(f"{label:20}: {report[key]}")
        print(f"{'Malformed messages':20}: {len(report['malformed_messages'])}")
        for method, count in report["methods"].items():
            print(f"  {method}: {count}")
        if report["latency_ms"]["samples"]:
            print(f"Average latency: {report['latency_ms']['average']} ms")
    issues = report["rpc_errors"] + report["orphan_responses"] + report["unfinished_requests"] + report["duplicate_ids"] + len(report["malformed_messages"])
    return 1 if args.strict and issues else 0

if __name__ == "__main__":
    raise SystemExit(main())
