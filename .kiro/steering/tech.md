# Tech — Agent Studio

## Stack
- Python 3 standard library only for the web server (`http.server`) and the
  job runner. No pip installs required to run the app.
- ffmpeg / ffprobe for video assembly and verification (already on the machine).
- Static HTML/CSS/JS frontend, no framework, no build step.
- Jobs are directories under `jobs/<id>/` with a `job.json` state file.

## Rules
- Never fake a stage. If a stage needs a hosted model (script drafting,
  image generation, TTS) and no key is configured, it must fail loudly
  naming the missing key. A stub that pretends to work is a bug.
- Video output is always 1080x1920 H.264 + AAC, 30–60 s.
- Subtitles: ASS format, BorderStyle 1 (outline only), transparent
  BackColour. Any box behind subtitle text fails QA.
- The `/.kiro` directory is committed. Never add it to `.gitignore`.
- Secrets (API keys) live in `.env`, never in code, never committed.
- Keep the app runnable with zero installs: `python3 app/server.py`.
