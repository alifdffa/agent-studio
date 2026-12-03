# Agent Studio — status (2026-11-19, Kiroween step 1)

## What is installed
- **Kiro CLI 3.5.0** at `~/.local/bin/kiro-cli` (official installer,
  `curl -fsSL https://cli.kiro.dev/install | bash`). `kiro-cli --version`
  works. **Not logged in** (`kiro-cli whoami` → "Not logged in").
  Agent features need a sign-in — see "User-side steps" below.
- ffmpeg 8.1.2, Python 3, Node 24 (already on the VM).

## What the scaffold contains
`~/workspace/kiroween/agent-studio/` — local git repo, 2 commits, clean tree.
- **App (runnable, zero installs):** `python3 app/server.py` → http://localhost:8000
  - Web UI: scenario form, demo video, job list, Approve / Send back.
  - JSON API: `POST /api/jobs`, `GET /api/jobs[/<id>]`,
    `POST /api/jobs/<id>/approve`, `GET /demo/video`.
  - Pipeline (`app/pipeline/`): six stages + job runner + QA-gate CLI +
    a small MCP server (stdio, 3 tools).
- **`.kiro/` (committed, NOT gitignored — verified):** steering
  (product/tech/structure), spec (requirements/design/tasks), six department
  agents, QA-gate hook, MCP settings.
- **Demo:** sample scenarios (gravity + fire), reference to the real gravity
  test Short (47.9 s, 1080×1920).
- **Style rules baked in** (user feedback 2026-11-19): English; ONE character
  (Bimo only, Batu dropped); pose snaps ARE the movement — keep them; NO
  screen shake; subtitles only, black outline, no box, no beat text/pills.

## Verified this session
- `kiro-cli --version` → 3.5.0. All modules compile.
- QA gate both ways: v2 captions → PASS (exit 0); v1 captions → FAIL on the
  subtitle check (exit 1, BorderStyle=4).
- Server smoke test: index 200, jobs API works, demo video serves (12 MB),
  MCP `tools/list` returns 3 tools.
- End-to-end job (fire scenario, id `7fcdd4c2`): all six stages ran —
  script template, visuals reused, animation done, voice reused, edit done,
  **QA pass**. Approve-before-QA correctly refused.
- Honest gaps: Script/Visuals/Voice are template-or-reuse until a model is
  wired (they fail loudly naming the missing key — nothing is faked). The
  smoke-test job's Edit rebuilt the v1 video while QA checked the current
  v2 captions — a future hardening item is to extract captions from the
  rendered video itself. No GitHub repo, no Devpost submission yet.

## Free credits — verdict: NO CATCH on money, but read the fine print
Checked the official Devpost rules §4 and the Credit Request Form itself
(https://forms.gle/ykuadfNyNdWdbJfH9).
- **No payment, no credit card, no subscription, no auto-charge.** The
  rules open with "NO PURCHASE OR PAYMENT NECESSARY TO ENTER OR WIN."
- What the form/rules actually require: (1) a free Kiro account and your
  **Kiro user ID or AWS account ID** — requests without one are declined;
  (2) you must **name a hackathon category** or the request is declined;
  (3) project details; (4) request by **Dec 1, 2026 12:00 PT**; (5) one code
  per entrant; redeem by Dec 4, credits expire Dec 31.
- The catches that do exist: credits are **not guaranteed** — first-come,
  first-served while supplies last, reviewed in batches Mon–Fri US business
  hours (allow 48 business hours). The form says "If we ask you to verify
  your identity, your code will be sent in our next batch after you're
  verified" — identity verification is possible but conditional, and no
  vendor is named anywhere in the official rules (a third-party deals site
  names "Didit" — unverified, not in the rules). Prize winners separately
  face identity/tax verification (W-8/W-9) — that's for winning, not credits.
- The form's field list could not be read directly (Google Forms renders
  fields in JS; the text fetch shows only the header/rules). The facts above
  come from the form's own text + the official rules, which agree.
- Note: one third-party deals site claims Indonesia is excluded — that is
  WRONG. The official rules §3 excluded list (Quebec, Argentina, Brazil,
  Italy, Philippines, Russia, Cuba, Iran, North Korea, Syria, Belarus,
  Crimea, DNR/LNR, UAE, US-sanctioned) does not include Indonesia, and the
  rules were updated Nov 16, 2026 to include residents of Australia.

## User-side steps remaining (only the user can do these)
1. **Create a free Kiro account** (GitHub / Google / AWS Builder ID) and get
   the Kiro user ID: install is done; run `kiro-cli login` (browser sign-in)
   or sign up at app.kiro.dev. This also unlocks running the agents in Kiro.
   Free tier is 50 credits/month, no card required.
2. **Register for Kiroween on Devpost** (free Devpost account, "Join Hackathon").
3. **Submit the Credit Request Form** with the Kiro user ID + category
   (Skeleton Crew fits Agent Studio best; Best Startup is the bonus target)
   before Dec 1 12:00 PT.
4. **Create the public GitHub repo** (user's GitHub account) and push this
   scaffold; the `/.kiro` directory must be in it.
5. **Demo video (<3 min, YouTube) + Devpost submission** before Dec 4 22:00 UTC.
6. **Founder angle (user, 2026-11-19):** build Agent Studio as a REAL product,
   not just a hackathon entry — a tool that turns a "what if" idea into a
   finished Short, with the what-if channel as its first customer/demo.
