# Demo

## The proof video
**"What if gravity disappeared for 10 seconds?"** — 47.9 s, 1080×1920,
English, low-poly, deliberately janky animation, subtitles only (black
outline, no boxes). Built by this department before this repo existed.

The file lives in the original workspace (not copied here, to keep this repo
small): `~/workspace/whatif/edits/whatif-test-01-gravitasi.mp4`
The app serves it at `GET /demo/video` when the file is present.

## Sample scenarios
- `sample-scenario-gravity.md` — the gravity test Short's script (done).
- `sample-scenario-fire.md` — "What if humans never discovered fire?"
  (next in the queue; paste it into the app to run it).

## Demo video for Devpost (recorded, 103.5 s)
`agent-studio-demo.mp4` — 1280x720, 103.5 s, under the 3-minute limit.
Recorded 2026-12-03 from a real run of this app (job `71af460b`, scenario
"What if humans never discovered fire?"): the idea typed in, the six stages
running, the QA gate passing, a human clicking Approve, then the finished
Short playing in full.

Structure: title card (4 s), real screencast (44.6 s, paced: the typing and
the QA/approve beats play slow, the long edit wait plays fast), "The
finished Short" card (3 s), the Short itself (47.9 s, pillarboxed, with its
own audio), outro card (4 s).

The Short in the video is the v2 gravity Short,
`~/workspace/whatif/edits/whatif-test-01-gravitasi-v2.mp4` — the literal
output of the recorded fire job's edit stage (re-rendered by
`whatif/build_v2.py` at 00:27 UTC 2026-12-03), QA-passed on all six checks.
The v1 file above is the older proof video the app serves at `/demo/video`.

Honesty note: the stages are template-or-reuse until a model is wired
(script is a template draft, visuals and voice reuse existing assets, edit
re-runs the proven build script, QA checks are real). The video shows what
the app actually does; nothing is faked. The job card says so on screen.

Recorded with `record-demo.cjs` (Node CDP against the Playwright headless
shell), cards with `make_cards.sh`, assembled with `assemble.sh`.
Working files (frames, cards, intermediates) are gitignored; the mp4 is
uploaded to Devpost separately, not committed.
