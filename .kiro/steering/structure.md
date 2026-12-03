# Structure — Agent Studio

```
app/
  server.py            stdlib web server + JSON API (port 8000)
  pipeline/
    stages.py          the six stage implementations
    runner.py          job state machine + QA-gate enforcement
  static/              index.html, app.js, style.css (no framework)
.kiro/
  steering/            product.md, tech.md, structure.md (this file)
  specs/agent-studio/  requirements.md, design.md, tasks.md
  agents/              one file per department agent
  hooks/               qa-gate.json — QA runs automatically after Edit
  settings/mcp.json    MCP servers for pipeline tools
demo/                  sample scenarios + reference to the gravity test Short
jobs/                  job outputs (gitignored, never committed)
```

## Conventions
- One stage = one function in `stages.py`, one agent in `.kiro/agents/`.
- A stage returns `{"status", "output", "note"}`. Status is one of:
  `done`, `template`, `reused`, `preview`, `pass`, `fail`.
- The runner is the only place that changes job status. The QA gate in
  `runner.approve_job` refuses to approve any job whose QA did not pass.
- The demo video is served from the original what-if workspace, not copied
  into this repo, so the repo stays small and the demo stays the real file.
