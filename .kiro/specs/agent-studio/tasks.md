# Tasks — Agent Studio

- [x] 1. Scaffold the repo: README, MIT LICENSE, .gitignore (never ignores .kiro)
- [x] 2. Implement the stdlib-only web server (`app/server.py`) with the jobs API
- [x] 3. Implement the six pipeline stages (`app/pipeline/stages.py`)
  - [x] 3.1 Script: template draft + fact checklist; full draft stubbed on KIRO_API_KEY
  - [x] 3.2 Visuals: reuse consistent stills; generation stubbed on KIRO_API_KEY
  - [x] 3.3 Animation: ffmpeg motion plan (zooms + pose snaps)
  - [x] 3.4 Voice: reuse narration; TTS stubbed on KIRO_API_KEY
  - [x] 3.5 Edit: delegate to proven whatif/build.py, else silent preview
  - [x] 3.6 QA: ffprobe checks + ASS subtitle-rule parse (BorderStyle must be 1)
- [x] 4. Implement the job runner with the QA gate (`app/pipeline/runner.py`)
- [x] 5. Build the web UI (scenario form, demo video, job list, approve/send-back)
- [x] 6. Write Kiro steering files (product, tech, structure)
- [x] 7. Write this spec (requirements, design, tasks)
- [x] 8. Write the six department agents (`.kiro/agents/`)
- [x] 9. Write the QA-gate hook (`.kiro/hooks/qa-gate.json`) and MCP config
- [x] 10. Verify: compile all modules, run QA against the real gravity video
      (must pass) and v1 captions (must fail), smoke-test the server
- [ ] 11. Wire real model calls for Script / Visuals / Voice (needs a Kiro
      login or KIRO_API_KEY — user-side step)
- [ ] 12. Record the demo video (<3 min, YouTube) and write the Devpost
      submission text
- [ ] 13. Create the public GitHub repo and push (user's GitHub account)
- [ ] 14. Submit on Devpost before 2026-12-04 22:00 UTC
