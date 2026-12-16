#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Minimal DSH (DeepSeek Harness) local API client used by video-flow.

Environment:
  DSH_API_BASE        Base URL of the local DSH web server (default: http://127.0.0.1:3080)
  DSH_LAUNCH_TOKEN    Launch token shown in the DSH login URL (preferred)
  DSH_WEB_URL_FILE    File containing the login URL (default: ~/.dsh/web-url.txt)

Usage:
  python dsh_api.py state <sessionId>
  python dsh_api.py events <sessionId> [throughSeq] [maxMessages]
  python dsh_api.py prompt <sessionId> <file-with-text>
  python dsh_api.py prompt-raw <sessionId> <file-with-json-content-parts>
"""
import json
import os
import re
import sys
import uuid
from pathlib import Path

import requests

BASE = os.environ.get("DSH_API_BASE", "http://127.0.0.1:3080").rstrip("/")
DEFAULT_URL_FILE = Path.home() / ".dsh" / "web-url.txt"


def _launch_token():
    token = os.environ.get("DSH_LAUNCH_TOKEN", "").strip()
    if token:
        return token
    url_file = Path(os.environ.get("DSH_WEB_URL_FILE", str(DEFAULT_URL_FILE))).expanduser()
    raw = url_file.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"token=([A-Za-z0-9_\-]+)", raw)
    if not m:
        raise SystemExit("launch token not found; set DSH_LAUNCH_TOKEN or DSH_WEB_URL_FILE")
    return m.group(1)


def make_session():
    """Exchange the launch token for a browser session cookie on the local DSH server."""
    token = _launch_token()
    s = requests.Session()
    r = s.get(BASE + "/?token=" + token, allow_redirects=False, timeout=20)
    if r.status_code not in (302, 303):
        raise SystemExit("token exchange failed: HTTP %s" % r.status_code)
    return s


def call(s, method, args):
    """Invoke a DSH gateway RPC method and return its value."""
    body = {
        "type": "client-request",
        "rpcId": "video-flow-" + uuid.uuid4().hex[:10],
        "method": method,
        "payload": {"args": args},
    }
    r = s.post(BASE + "/api/" + method, json=body, timeout=90)
    r.raise_for_status()
    d = r.json()
    res = d.get("result") or {}
    if not res.get("ok"):
        err = res.get("error") or {}
        raise SystemExit("RPC error %s: %s" % (err.get("code"), err.get("message")))
    return res.get("value")


def part_text(p):
    t = p.get("type")
    if t == "text":
        return p.get("text", "")
    if t == "image":
        return "[image %s %s]" % (p.get("mediaType"), p.get("name") or "")
    if t == "file":
        return "[file receipt=%s]" % p.get("receiptId")
    return "[%s]" % t


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    cmd, sid = sys.argv[1], sys.argv[2]
    s = make_session()
    if cmd == "state":
        print(json.dumps(call(s, "session/state", {"request": {"sessionId": sid}}), ensure_ascii=False))
    elif cmd == "events":
        through = int(sys.argv[3]) if len(sys.argv) > 3 else -1
        maxm = int(sys.argv[4]) if len(sys.argv) > 4 else 40
        v = call(s, "session/events", {"request": {
            "address": {"kind": "session", "sessionId": sid},
            "throughSeq": through, "maxMessages": maxm}})
        out = []
        for rec in v.get("records") or []:
            ev = rec.get("event") or rec
            data = ev.get("data") or {}
            mt = ev.get("type") or ""
            msg = data.get("message")
            if msg is None and mt == "user/message":
                msg = {"role": "user", "content": data.get("content") or []}
            if msg and msg.get("role") in ("user", "assistant"):
                parts = []
                for p in msg.get("content") or []:
                    if p.get("type") == "reasoning":
                        continue
                    parts.append(part_text(p))
                out.append({"seq": ev.get("seq"), "type": ev.get("type"),
                            "role": msg.get("role"), "text": "\n".join(parts)})
        print(json.dumps({"cursor": v.get("cursor"), "hasMore": v.get("hasMore"), "records": out},
                         ensure_ascii=False, indent=1))
    elif cmd == "prompt":
        text = Path(sys.argv[3]).read_text(encoding="utf-8")
        req = {"requestId": "video-flow-" + uuid.uuid4().hex[:12], "sessionId": sid, "mode": "queue",
               "content": [{"type": "text", "text": text}]}
        print(json.dumps(call(s, "session/prompt", {"request": req}), ensure_ascii=False))
    elif cmd == "prompt-raw":
        content = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
        req = {"requestId": "video-flow-" + uuid.uuid4().hex[:12], "sessionId": sid, "mode": "queue",
               "content": content}
        print(json.dumps(call(s, "session/prompt", {"request": req}), ensure_ascii=False))
    else:
        raise SystemExit("unknown command " + cmd)


if __name__ == "__main__":
    main()
