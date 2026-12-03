# Agent Studio — a Kiro-powered "what if" Shorts department

**Kiroween 2026 entry (direction A).** One web app that turns a "what if"
scenario into a finished vertical Short through a chain of specialist agents:
Script → Visuals → Animation → Voice → Edit → QA gauntlet. A human approves
before anything is published — no agent can press publish itself.

Built with **Kiro** (CLI 3.5.0): the whole pipeline is driven by the spec in
`.kiro/specs/agent-studio/`, the steering files in `.kiro/steering/`, the
department agents in `.kiro/agents/`, and the QA hook in `.kiro/hooks/`.

## The idea

"What if" explainer Shorts (English, international audience) in a low-poly 3D
style with one consistent character (Bimo — boy in a red beanie) and
deliberately janky animation — stiff movement, awkward pose snaps (the snaps
ARE the movement), deadpan faces — as the comedic signature. No screen
shake. Quality stays high in script, voice, captions, audio and pacing.
Subtitles for the narrator only: plain text with a black outline, no box
behind it, no other on-screen text.

Proof it works: the gravity test Short —
`demo/` references `whatif-test-01-gravitasi.mp4` (47.9 s, 1080×1920,
"What if gravity disappeared for 10 seconds?"), built by this exact
department before this repo existed.

## Run it (no install, Python 3 only)

```bash
python3 app/server.py            # serves http://localhost:8000
```

Open the page, type a scenario (e.g. "What if humans never discovered
fire?"), and press **Run pipeline**. Jobs run stage by stage; each stage's
output is shown, and the finished video waits at the QA gate until you
press **Approve** or **Send back**.

## How the pipeline works

| Stage | Agent | Real today | Needs |
|-------|-------|-----------|-------|
| 1 Script | `script-writer` | Template draft + fact checklist from the scenario | A model call for a full draft (stubbed; set `KIRO_API_KEY` or run inside Kiro) |
| 2 Visuals | `visual-designer` | Reuses consistent character stills when they exist | Image-generation API key (stubbed) |
| 3 Animation | `animator` | Real: ffmpeg pose-to-pose / zoom-pan motion | — |
| 4 Voice | `voice` | Reuses narration when it exists | TTS API key (stubbed) |
| 5 Edit | `editor` | Real: ffmpeg assembly, 1080×1920, subtitles with black outline, no boxes | ffmpeg (installed) |
| 6 QA | `qa-gauntlet` | Real: automated checks (resolution, duration, caption sync, subtitle rule) + fresh-agent verdict | — |

Stages that need an API key are clearly stubbed in
`app/pipeline/stages.py` — they fail loudly with what to set, instead of
pretending to work. The Edit and QA stages run for real on this machine.

## Repo layout

```
app/
  server.py            stdlib-only web server + JSON API (no dependencies)
  pipeline/            the six stages (stages.py) + job runner (runner.py)
  static/              the web UI (index.html, app.js, style.css)
.kiro/
  steering/            product, tech and structure rules the agents follow
  specs/agent-studio/  requirements / design / tasks (the Kiro spec)
  agents/              the six department agents
  hooks/               qa-gate hook: QA runs automatically after Edit
  settings/mcp.json    MCP server config for the pipeline tools
demo/                  sample scenarios + the gravity test Short reference
jobs/                  job outputs (gitignored)
```

## Kiro usage

Open this repo in Kiro (`kiro-cli` in this directory once logged in, or the
Kiro IDE) and ask it to run the spec: `.kiro/specs/agent-studio/tasks.md`.
Kiro reads the steering files and specs automatically; the hooks fire the QA
gate after every Edit. The `/.kiro` directory is intentionally committed —
do not gitignore it (that would disqualify the Kiroween submission).

## License

MIT — see `LICENSE`.
