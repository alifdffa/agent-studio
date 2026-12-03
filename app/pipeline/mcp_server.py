#!/usr/bin/env python3
"""Minimal MCP server (stdio, JSON-RPC) for the Agent Studio pipeline tools.

Exposes three tools, all local — no network, no hosted model:
  - pipeline_run_stage: run one named stage for a job
  - pipeline_job_state: read a job's job.json
  - pipeline_qa: run the QA gate on a video file

This is a small hand-rolled implementation of the MCP stdio protocol
(initialize / tools/list / tools/call), enough for Kiro to call the tools.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import runner  # noqa: E402
from stages import qa_stage  # noqa: E402


TOOLS = [
    {"name": "pipeline_run_stage",
     "description": "Run one pipeline stage (script|visuals|animation|voice|edit|qa) for a job.",
     "inputSchema": {"type": "object",
                     "properties": {"job_id": {"type": "string"},
                                    "stage": {"type": "string"}},
                     "required": ["job_id", "stage"]}},
    {"name": "pipeline_job_state",
     "description": "Read a job's current state (stages, status, approval).",
     "inputSchema": {"type": "object",
                     "properties": {"job_id": {"type": "string"}},
                     "required": ["job_id"]}},
    {"name": "pipeline_qa",
     "description": "Run the QA gate (resolution, duration, audio, subtitle rule) on a video.",
     "inputSchema": {"type": "object",
                     "properties": {"video": {"type": "string"},
                                    "captions": {"type": "string"}},
                     "required": ["video"]}},
]


def handle(req):
    method = req.get("method")
    if method == "initialize":
        return {"protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "whatif-pipeline", "version": "0.1.0"}}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        name = req["params"]["name"]
        args = req["params"].get("arguments", {})
        if name == "pipeline_job_state":
            result = runner.load_job(args["job_id"])
        elif name == "pipeline_qa":
            result = qa_stage(".", args["video"], args.get("captions"))
        elif name == "pipeline_run_stage":
            job = runner.load_job(args["job_id"])
            result = {"job": job["id"], "stage": args["stage"],
                      "note": "Run whole jobs via POST /api/jobs; "
                              "single-stage runs are not yet supported."}
        else:
            raise ValueError(f"unknown tool {name}")
        return {"content": [{"type": "text",
                             "text": json.dumps(result, indent=2)}]}
    if method in ("notifications/initialized", "notifications/cancelled"):
        return None
    raise ValueError(f"unsupported method {method}")


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            result = handle(req)
            resp = {"jsonrpc": "2.0", "id": req.get("id")}
            if result is None:
                continue
            resp["result"] = result
        except Exception as e:  # noqa: BLE001
            resp = {"jsonrpc": "2.0", "id": req.get("id", 0),
                    "error": {"code": -32603, "message": str(e)}}
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
