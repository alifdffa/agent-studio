"""Agent Studio — pipeline stages.

Each stage is one department agent's job. Stages that can run locally do so
for real (ffmpeg assembly, automated QA checks). Stages that need a hosted
model (script draft, image generation, TTS) are explicit stubs: they fail
loudly naming the missing key instead of pretending to work.

Environment:
  KIRO_API_KEY   model calls for Script / Visuals / Voice (when running outside Kiro)
  WHATIF_DIR     path to the original what-if workspace (default ~/workspace/whatif)
  FFMPEG         ffmpeg binary (default: ffmpeg on PATH)
"""
import json
import os
import subprocess
import uuid

WHATIF_DIR = os.path.expanduser(os.environ.get("WHATIF_DIR", "~/workspace/whatif"))
FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
FFPROBE = os.environ.get("FFPROBE", "ffprobe")


class StageError(Exception):
    pass


def _needs_key(stage, key):
    raise StageError(
        f"{stage} needs a hosted model call — set {key} or run this stage "
        "inside Kiro (which supplies the model). Nothing was faked."
    )


# ---------------------------------------------------------------- stage 1
def script_stage(job_dir, scenario):
    """Draft the ~120-word script in 3 beats + a fact checklist.

    Full LLM drafting is a stub (needs KIRO_API_KEY). The template draft below
    is structurally complete and honest about what still needs a fact check.
    """
    if not os.environ.get("KIRO_API_KEY"):
        # Template draft: beats + slots, facts flagged for verification.
        draft = (
            f"# What If — {scenario}\n\n"
            "Format: YouTube Short, 1080x1920 vertical, ~45 seconds, ENGLISH.\n"
            "Style: low-poly 3D, Bimo (boy in red beanie) + Batu (stone friend).\n"
            "Animation deliberately a little janky ON PURPOSE (comedic style).\n\n"
            "## Beats\n"
            "HOOK (0-5s): one surprising sentence that states the scenario.\n"
            "BEAT 1 (5-18s): the first immediate consequence.\n"
            "BEAT 2 (18-32s): the chaos spreads.\n"
            "BEAT 3 (32-44s): the reversal / payoff.\n"
            "CLOSER (44-47s): comment hook question.\n\n"
            "## Facts to verify before recording\n"
            "- [ ] every number in the script has a source\n"
            "- [ ] no invented physics\n"
            "- [ ] hook lands in the first 2 seconds\n"
        )
        path = os.path.join(job_dir, "script.md")
        with open(path, "w") as f:
            f.write(draft)
        return {
            "status": "template",
            "output": path,
            "note": "Template draft only — set KIRO_API_KEY (or run in Kiro) "
                    "for a full model-written script.",
        }
    _needs_key("Script", "KIRO_API_KEY")


# ---------------------------------------------------------------- stage 2
def visuals_stage(job_dir, script_path):
    """Scene stills with consistent characters.

    Stub unless matching stills already exist in the what-if workspace.
    """
    assets = os.path.join(WHATIF_DIR, "assets")
    stills = sorted(
        f for f in os.listdir(assets)
        if f.lower().endswith((".webp", ".png", ".jpg")) and "scene" in f.lower()
    ) if os.path.isdir(assets) else []
    if stills:
        return {"status": "reused", "output": stills,
                "note": f"Reused {len(stills)} existing stills from {assets}."}
    _needs_key("Visuals", "KIRO_API_KEY")


# ------------------------------------------------------------- stage 3 + 5
def animation_stage(job_dir, stills):
    """Motion for the stills: slow zooms + deliberate pose snaps (ffmpeg).

    Real implementation — same zoompan approach as the original build.py.
    Returns the per-scene motion plan; Edit renders it.
    """
    plan = []
    for i, still in enumerate(stills):
        plan.append({"image": still, "zoom_from": 1.00, "zoom_to": 1.08,
                     "snap": i > 0})
    path = os.path.join(job_dir, "motion-plan.json")
    with open(path, "w") as f:
        json.dump(plan, f, indent=2)
    return {"status": "done", "output": path}


def voice_stage(job_dir, script_path):
    """Narration audio. Stub unless a narration file already exists."""
    audio = os.path.join(WHATIF_DIR, "audio", "narration.mp3")
    if os.path.isfile(audio):
        return {"status": "reused", "output": audio,
                "note": "Reused existing narration (gravity test)."}
    _needs_key("Voice", "KIRO_API_KEY")


def edit_stage(job_dir, motion_plan_path, narration_path=None):
    """Assemble 1080x1920 video with subtitles (black outline, NO boxes).

    Real implementation when stills + narration exist: delegates to the
    current what-if build script (build_v2.py — subtitles-only, pose-to-pose
    motion; falls back to build.py), which is the proven assembler.
    Without narration, produces a silent preview render from the stills.
    """
    build_py = os.path.join(WHATIF_DIR, "build_v2.py")
    out_name = "whatif-test-01-gravitasi-v2.mp4"
    if not os.path.isfile(build_py):
        build_py = os.path.join(WHATIF_DIR, "build.py")
        out_name = "whatif-test-01-gravitasi.mp4"
    if narration_path and os.path.isfile(build_py):
        r = subprocess.run(
            ["python3", build_py], cwd=WHATIF_DIR,
            capture_output=True, text=True, timeout=900)
        if r.returncode != 0:
            raise StageError(f"{os.path.basename(build_py)} failed: {r.stderr[-500:]}")
        out = os.path.join(WHATIF_DIR, "edits", out_name)
        return {"status": "done", "output": out,
                "note": f"Assembled by whatif/{os.path.basename(build_py)} (proven)."}
    # Silent preview from stills alone.
    plan = json.load(open(motion_plan_path))
    imgs = [os.path.join(WHATIF_DIR, "assets", p["image"]) for p in plan]
    imgs = [p for p in imgs if os.path.isfile(p)]
    if not imgs:
        raise StageError("Edit has no stills to assemble.")
    out = os.path.join(job_dir, "preview.mp4")
    inputs, filters = [], []
    for i, img in enumerate(imgs):
        inputs += ["-framerate", "30", "-loop", "1", "-t", "3", "-i", img]
        filters.append(
            f"[{i}:v]scale=1152:2048,"
            f"zoompan=z='1.0+0.08*on/90':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d=1:s=1080x1920:fps=30,setsar=1[v{i}]")
    concat = "".join(f"[v{i}]" for i in range(len(imgs)))
    filters.append(f"{concat}concat=n={len(imgs)}:v=1:a=0,format=yuv420p[vout]")
    cmd = ([FFMPEG, "-y"] + inputs + ["-filter_complex", ";".join(filters),
           "-map", "[vout]", "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "23", out])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise StageError(f"ffmpeg preview failed: {r.stderr[-500:]}")
    return {"status": "preview", "output": out,
            "note": "Silent preview (no narration yet) — full edit needs Voice."}


# ---------------------------------------------------------------- stage 6
def qa_stage(job_dir, video_path, captions_path=None):
    """Automated QA gate. Returns a list of checks; any fail blocks publish.

    Checks: file exists, 1080x1920, duration 30–60 s, audio present,
    and (when a captions file is given) subtitles use black outline with
    NO background box.
    """
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "pass": bool(ok), "detail": detail})

    if not os.path.isfile(video_path):
        check("video exists", False, video_path)
        return {"status": "fail", "checks": checks}
    check("video exists", True)
    r = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries",
         "stream=width,height,codec_type", "-show_entries", "format=duration",
         "-of", "json", video_path],
        capture_output=True, text=True, timeout=60)
    try:
        info = json.loads(r.stdout)
        v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
        a = [s for s in info["streams"] if s["codec_type"] == "audio"]
        check("resolution 1080x1920",
              v["width"] == 1080 and v["height"] == 1920,
              f"{v['width']}x{v['height']}")
        dur = float(info["format"]["duration"])
        check("duration 30-60s", 30 <= dur <= 60, f"{dur:.1f}s")
        check("has audio", len(a) > 0)
    except Exception as e:  # noqa: BLE001
        check("probe video", False, str(e))
    if captions_path and os.path.isfile(captions_path):
        text = open(captions_path, errors="ignore").read()
        # ASS style fields: Name,Fontname,Fontsize,Primary,Secondary,Outline,
        # BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,
        # Angle,BorderStyle,...  BorderStyle 1 = outline only, 3 = opaque box.
        style_ok, style_detail = False, "no Style line found"
        for line in text.splitlines():
            if line.startswith("Style:"):
                fields = [f.strip() for f in line[len("Style:"):].split(",")]
                if len(fields) > 15:
                    style_ok = fields[15] == "1"
                    style_detail = f"BorderStyle={fields[15]}"
                break
        check("subtitles: outline only, no box", style_ok, style_detail)
        check("no big beat text in captions",
              "GRAVITY GONE" not in text and "EVERYTHING FLOATS" not in text)
    failed = [c for c in checks if not c["pass"]]
    return {"status": "pass" if not failed else "fail", "checks": checks}


STAGES = [
    ("script", script_stage),
    ("visuals", visuals_stage),
    ("animation", animation_stage),
    ("voice", voice_stage),
    ("edit", edit_stage),
    ("qa", qa_stage),
]
