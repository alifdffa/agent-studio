"""Job runner: runs the six stages in order, records each stage result.

A job is a directory under jobs/<id>/ with job.json (state) and stage outputs.
The QA gate is enforced here: a job whose QA fails can never reach
"approved". Publishing itself is deliberately NOT implemented — approving a
job only marks it approved; the human posts it.
"""
import json
import os
import time
import uuid

from stages import (STAGES, StageError, animation_stage, edit_stage,
                    qa_stage, script_stage, visuals_stage, voice_stage)

JOBS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "..", "jobs")
JOBS_DIR = os.path.normpath(JOBS_DIR)

ORDER = ["script", "visuals", "animation", "voice", "edit", "qa"]


def new_job(scenario):
    job_id = uuid.uuid4().hex[:8]
    job_dir = os.path.join(JOBS_DIR, job_id)
    os.makedirs(job_dir, exist_ok=True)
    job = {"id": job_id, "scenario": scenario, "status": "created",
           "stages": {}, "created_at": time.time(), "approved": False}
    _save(job_dir, job)
    return job


def _save(job_dir, job):
    with open(os.path.join(job_dir, "job.json"), "w") as f:
        json.dump(job, f, indent=2)


def load_job(job_id):
    path = os.path.join(JOBS_DIR, job_id, "job.json")
    with open(path) as f:
        return json.load(f)


def list_jobs():
    out = []
    if not os.path.isdir(JOBS_DIR):
        return out
    for job_id in sorted(os.listdir(JOBS_DIR)):
        try:
            out.append(load_job(job_id))
        except Exception:  # noqa: BLE001
            continue
    return sorted(out, key=lambda j: j.get("created_at", 0), reverse=True)


def run_job(job_id):
    """Run stages sequentially. Returns the final job dict."""
    job_dir = os.path.join(JOBS_DIR, job_id)
    job = load_job(job_id)
    job["status"] = "running"
    _save(job_dir, job)
    ctx = {}
    try:
        r = script_stage(job_dir, job["scenario"])
        job["stages"]["script"] = r
        ctx["script"] = r.get("output")

        r = visuals_stage(job_dir, ctx.get("script"))
        job["stages"]["visuals"] = r
        ctx["stills"] = r.get("output", [])
        _save(job_dir, job)

        r = animation_stage(job_dir, ctx["stills"])
        job["stages"]["animation"] = r
        ctx["motion"] = r.get("output")
        _save(job_dir, job)

        r = voice_stage(job_dir, ctx.get("script"))
        job["stages"]["voice"] = r
        ctx["narration"] = r.get("output") if r.get("status") == "reused" else None
        _save(job_dir, job)

        r = edit_stage(job_dir, ctx.get("motion"), ctx.get("narration"))
        job["stages"]["edit"] = r
        ctx["video"] = r.get("output")
        _save(job_dir, job)

        caps = None
        from stages import WHATIF_DIR
        v2 = os.path.join(WHATIF_DIR, "captions-v2.ass")
        if os.path.isfile(v2):
            caps = v2
        r = qa_stage(job_dir, ctx.get("video"), caps)
        job["stages"]["qa"] = r
        job["status"] = "qa_pass" if r["status"] == "pass" else "qa_fail"
    except StageError as e:
        job["status"] = "blocked"
        job["error"] = str(e)
    except Exception as e:  # noqa: BLE001
        job["status"] = "error"
        job["error"] = f"{type(e).__name__}: {e}"
    _save(job_dir, job)
    return job


def approve_job(job_id, approve=True):
    """Human approval gate. Only qa_pass jobs can be approved."""
    job_dir = os.path.join(JOBS_DIR, job_id)
    job = load_job(job_id)
    if job["status"] != "qa_pass":
        raise StageError(f"cannot approve a job in status {job['status']} "
                         "(QA must pass first)")
    job["approved"] = bool(approve)
    job["status"] = "approved" if approve else "sent_back"
    _save(job_dir, job)
    return job
