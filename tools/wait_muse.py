#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Wait for a Muse video delivery message in the bridge session, then collect delivered files.

Environment:
  MUSE_SESSION_ID       Bridge session id shared by the local agent and Muse (required)
  MUSE_DELIVERY_MARK    Delivery message prefix (default: 【MUSE 视频交付)

Usage: python wait_muse.py <job_id> <after_seq> [timeout_sec] [poll_sec]
Exit 0 when a delivery message is found (text saved to outputs/<job>/.delivery_meta.json,
file attachments copied to outputs/<job>/raw/clips/ and verified against their sha256).
Exit 2 on timeout (prints any new non-delivery messages seen in the bridge session for information).
"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dsh_api as D  # noqa: E402

MARK = os.environ.get("MUSE_DELIVERY_MARK", "【MUSE 视频交付")
STORE = Path.home() / ".dsh" / "attachments" / "v1" / "files"


def bridge_session():
    sid = os.environ.get("MUSE_SESSION_ID", "").strip()
    if not sid:
        raise SystemExit("MUSE_SESSION_ID is not set (bridge session id shared with Muse)")
    return sid


def save_attachments(job, content):
    """Copy file attachments from the local DSH attachment store into outputs/<job>/raw/clips/."""
    out = []
    clips_dir = ROOT / "outputs" / job / "raw" / "clips"
    n = 0
    for p in content:
        if p.get("type") != "file":
            continue
        ref = p.get("attachment") or {}
        aid = ref.get("attachmentId") or ""
        sha = aid.split(":", 1)[1] if aid.startswith("sha256:") else aid
        name = ref.get("name") or "clip.mp4"
        src = STORE / sha[:2] / sha / name
        if not src.exists():
            out.append({"name": name, "sha256": sha, "bytes": ref.get("bytes"), "status": "missing-local"})
            continue
        blob = src.read_bytes()
        got = hashlib.sha256(blob).hexdigest()
        n += 1
        clips_dir.mkdir(parents=True, exist_ok=True)
        dst = clips_dir / ("%02d_%s" % (n, name))
        dst.write_bytes(blob)
        out.append({
            "file": "raw/clips/" + dst.name,
            "name": name,
            "sha256": got,
            "bytes": len(blob),
            "expected_sha256": sha,
            "verified": got == sha and (ref.get("bytes") in (None, len(blob))),
            "status": "saved",
        })
    return out


def main():
    job = sys.argv[1]
    after = int(sys.argv[2])
    timeout = float(sys.argv[3]) if len(sys.argv) > 3 else 120
    poll = float(sys.argv[4]) if len(sys.argv) > 4 else 8
    sid = bridge_session()
    outdir = ROOT / "outputs" / job
    outdir.mkdir(parents=True, exist_ok=True)
    s = D.make_session()
    t0 = time.time()
    seen = set()
    while True:
        st = D.call(s, "session/state", {"request": {"sessionId": sid}})
        cur = st.get("cursor") or 0
        if cur > after:
            v = D.call(s, "session/events", {"request": {
                "address": {"kind": "session", "sessionId": sid},
                "throughSeq": cur, "maxMessages": 40}})
            for rec in v.get("records") or []:
                ev = rec.get("event") or rec
                seq = ev.get("seq") or 0
                if seq <= after or seq in seen:
                    continue
                if ev.get("type") != "user/message":
                    continue
                data = ev.get("data") or {}
                content = data.get("content") or []
                if not isinstance(content, list):
                    continue
                text = "\n".join(p.get("text", "") for p in content if p.get("type") == "text")
                if text.lstrip().startswith("[memsearch]") or text.startswith("Time sampled") or text.startswith("<system-reminder>"):
                    continue
                seen.add(seq)
                if text.lstrip().startswith("【MUSE 视频派单"):
                    continue
                if MARK in text:
                    saved = save_attachments(job, content)
                    (outdir / "delivery.txt").write_text(text, encoding="utf-8")
                    meta = {"seq": seq, "text": text, "files": saved}
                    (outdir / ".delivery_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
                    print("DELIVERY_FOUND seq=%s files=%d" % (seq, len(saved)))
                    for f in saved:
                        print(json.dumps(f, ensure_ascii=False))
                    print(text[:3000])
                    return 0
                print("NEW_MSG seq=%s: %s" % (seq, text[:1200]))
        if time.time() - t0 > timeout:
            print("TIMEOUT cursor=%s after_seq=%s" % (cur, after))
            return 2
        time.sleep(poll)


if __name__ == "__main__":
    sys.exit(main())
