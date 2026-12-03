# Design — Agent Studio

## Overview
A small Python web app (stdlib only) plus a six-stage pipeline. The web
server owns the HTTP surface and job state; the pipeline owns the work. The
QA gate is enforced in the runner, not the UI, so it cannot be bypassed
from the browser.

## Architecture
```
browser ──► server.py (http.server, ThreadingHTTPServer)
                │  GET/POST /api/jobs, /api/jobs/<id>, /approve, /demo/video
                ▼
            runner.py (job state machine, jobs/<id>/job.json)
                │  runs stages in order, saves state after each one
                ▼
            stages.py (script, visuals, animation, voice, edit, qa)
                │  real where possible (ffmpeg), loud stubs where a key is needed
                ▼
            jobs/<id>/  (script.md, motion-plan.json, video, job.json)
```

## Components
- **server.py**: routes, JSON responses, static file serving. Jobs run on a
  background thread so the UI stays responsive.
- **runner.py**: `new_job`, `run_job`, `approve_job`, `list_jobs`. The only
  code allowed to change job status. `approve_job` raises unless the job is
  `qa_pass`.
- **stages.py**: one function per stage, each returning
  `{"status", "output", "note"}`. Edit delegates to the current
  `~/workspace/whatif/build_v2.py` (subtitles-only, pose-to-pose; falls back
  to `build.py`) when narration exists; otherwise it renders a silent
  preview from the stills. QA probes the video with ffprobe and
  parses the ASS subtitle style (BorderStyle must be 1, outline only).

## Correctness properties
- A job that fails QA can never be approved (enforced in the runner).
- A stage without its key fails loudly; it never invents output.
- Subtitle rule is checked by parsing the real ASS file, not by trusting
  the stage's word.

## Testing strategy
- `python3 -m py_compile` on all modules.
- QA stage run directly against the real gravity test video
  (`whatif-test-01-gravitasi.mp4`) and its v2 captions: must pass.
- QA stage run against the v1 captions (box background): must fail the
  subtitle check.
- Server smoke test: start it, `GET /api/jobs`, `POST /api/jobs` with the
  fire scenario, confirm the job is created and runs.
