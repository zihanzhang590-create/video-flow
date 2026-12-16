#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Build outputs/<job>/manifest.json from spec.json + delivery metadata + raw clips + final video.

Usage: python finalize_job.py <job_id>
Writes manifest.json with sha256/bytes recorded for raw clips and the final MP4; fill the media
probe fields (width/height/fps/codec) and acceptance fields after running ffprobe / visual QA.

Environment:
  MUSE_SESSION_ID   Bridge session id (recorded in delivery.session_id when set)
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TZ = timezone(timedelta(hours=8))


def probe(path):
    """Optional ffprobe helper; returns {} when ffprobe is unavailable."""
    exe = shutil.which("ffprobe")
    if not exe:
        return {}
    try:
        out = subprocess.check_output([
            exe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)])
        d = json.loads(out.decode("utf-8", "ignore"))
    except Exception:
        return {}
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), {})
    fps = None
    fr = v.get("avg_frame_rate") or v.get("r_frame_rate") or ""
    if "/" in fr:
        num, den = fr.split("/", 1)
        if float(den or 0):
            fps = round(float(num) / float(den), 3)
    dur = (d.get("format") or {}).get("duration")
    return {
        "width": v.get("width"), "height": v.get("height"), "fps": fps,
        "duration_sec": round(float(dur), 3) if dur else None,
        "video_codec": v.get("codec_name"), "audio_codec": a.get("codec_name") or None,
    }


def file_info(path, rel):
    blob = path.read_bytes()
    info = {"path": rel, "sha256": hashlib.sha256(blob).hexdigest(), "bytes": len(blob)}
    info.update(probe(path))
    return info


def main():
    job = sys.argv[1]
    od = ROOT / "outputs" / job
    spec = json.loads((od / "spec.json").read_text(encoding="utf-8"))
    meta_p = od / ".delivery_meta.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else None
    clips = []
    cdir = od / "raw" / "clips"
    if cdir.exists():
        for i, p in enumerate(sorted(x for x in cdir.iterdir() if x.is_file()), 1):
            info = file_info(p, "outputs/%s/raw/clips/%s" % (job, p.name))
            info = dict({"index": i, "shot": i}, **info)
            clips.append(info)
    finals = sorted((od / "final").glob("*.mp4")) if (od / "final").exists() else []
    final = file_info(finals[0], "outputs/%s/final/%s" % (job, finals[0].name)) if finals else None
    cover = od / "cover.jpg"
    manifest = {
        "schema_version": "0.1",
        "job": job,
        "requester": spec.get("requester"),
        "created_at": datetime.now(TZ).isoformat(timespec="seconds"),
        "spec": spec,
        "generator": "muse",
        "engine": spec.get("route", "muse-cloud"),
        "revision": spec.get("revision", 1),
        "delivery": {
            "channel": "dsh-session-file",
            "session_id": os.environ.get("MUSE_SESSION_ID"),
            "via": "file-part",
            "delivered_at": None,
            "muse_report": {"text": (meta or {}).get("text", "")},
        },
        "raw_clips": clips,
        "edit": {"engine": "ffmpeg", "operations": [], "final": final},
        "cover": {"path": "outputs/%s/cover.jpg" % job if cover.exists() else None,
                  "sha256": hashlib.sha256(cover.read_bytes()).hexdigest() if cover.exists() else None},
        "credit_total": None,
        "budget_limit_credit": spec.get("budget_limit_credit"),
        "budget_confirmed_by": spec.get("budget_confirmed_by"),
        "status": "pending",
        "acceptance_notes": "",
    }
    (od / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"job": job, "clips": len(clips), "final": bool(final),
                      "ffprobe": bool(shutil.which("ffprobe"))}, ensure_ascii=False))


if __name__ == "__main__":
    main()
