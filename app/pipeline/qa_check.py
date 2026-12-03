#!/usr/bin/env python3
"""CLI wrapper for the QA gate, called by the .kiro/hooks/qa-gate.json hook.

Usage:
  python3 app/pipeline/qa_check.py --video <mp4> [--captions <ass>]

Exit 0 when QA passes, 1 when it fails (the hook blocks the job).
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stages import qa_stage  # noqa: E402


def main():
    p = argparse.ArgumentParser(description="Agent Studio QA gate")
    p.add_argument("--video", required=True)
    p.add_argument("--captions")
    args = p.parse_args()
    result = qa_stage(os.path.dirname(os.path.abspath(args.video)) or ".",
                      args.video, args.captions)
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
