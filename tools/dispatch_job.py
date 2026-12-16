#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Compose a MUSE video dispatch message from outputs/<job>/spec.json and post it to the bridge session.

Environment:
  MUSE_SESSION_ID   Bridge session id shared by the local agent and Muse (required unless --dry-run)

Usage:
  python dispatch_job.py <job_id> [--dry-run]
Writes outputs/<job>/dispatch.txt; without --dry-run posts it to the bridge session and prints the
session cursor *before* posting (use it as <after_seq> for wait_muse.py).
"""
import json
import os
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dsh_api as D  # noqa: E402


def fmt(value, default="[TBD]"):
    if value is None or value == "":
        return default
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def build_message(job, spec):
    fmt_ = spec.get("format") or {}
    dur = spec.get("duration") or {}
    subs = spec.get("subtitles") or {}
    story = spec.get("storyboard") or []
    lines = [
        "【MUSE 视频派单 job=%s】" % job,
        "- 目标: %s" % fmt(spec.get("goal")),
        "- 用途: %s" % fmt(spec.get("usage")),
        "- 总时长 / 单镜头时长: %s 秒 / %s" % (fmt(dur.get("total_sec")), fmt(dur.get("per_shot_sec"))),
        "- 画幅 / 分辨率 / 帧率: %s / %s / %s" % (fmt(fmt_.get("ratio")), fmt(fmt_.get("resolution")), fmt(fmt_.get("fps"))),
        "- 镜头数: %s" % fmt(spec.get("shots")),
        "- 风格锚点: %s" % fmt(spec.get("style_anchor")),
        "- 参考图 / 关键帧: %s" % ("；".join(spec.get("reference_images") or []) or "无"),
        "- 配音文案: %s" % fmt(spec.get("voiceover"), "none"),
        "- 字幕要求: %s" % fmt(subs, "none"),
        "- 音乐 / 音效: %s" % fmt(spec.get("music"), "none"),
        "- 文字/标题: %s" % fmt(spec.get("text"), "none"),
        "- 截止时间: %s" % fmt(spec.get("deadline")),
        "- 预算上限: %s" % fmt(spec.get("budget_limit_credit")),
        "- revision: %s" % spec.get("revision", 1),
    ]
    if story:
        lines.append("- 分镜:")
        for sh in story:
            if isinstance(sh, dict):
                lines.append("    - shot %s: %s（运镜: %s）" % (
                    sh.get("shot", "?"), sh.get("desc", "[TBD]"), sh.get("camera_motion", "static")))
            else:
                lines.append("    - %s" % sh)
    lines += [
        "- 交付方式: 请在桥接会话回帖【MUSE 视频交付 job=%s】，附 file 内容块或可下载 URL，"
        "并回报每个片段的实际时长/分辨率/帧率、模型或工具、耗时、是否带音频、备注。" % job,
        "- 记录文件: outputs/%s/spec.json" % job,
    ]
    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    job = sys.argv[1]
    dry = "--dry-run" in sys.argv[2:]
    od = ROOT / "outputs" / job
    spec = json.loads((od / "spec.json").read_text(encoding="utf-8"))
    msg = build_message(job, spec)
    (od / "dispatch.txt").write_text(msg, encoding="utf-8")
    print(msg)
    if dry:
        return
    sid = os.environ.get("MUSE_SESSION_ID", "").strip()
    if not sid:
        raise SystemExit("MUSE_SESSION_ID is not set (bridge session id shared with Muse)")
    s = D.make_session()
    st = D.call(s, "session/state", {"request": {"sessionId": sid}})
    before = st.get("cursor") or 0
    r = D.call(s, "session/prompt", {"request": {
        "requestId": "video-flow-" + uuid.uuid4().hex[:12],
        "sessionId": sid, "mode": "queue",
        "content": [{"type": "text", "text": msg}]}})
    print(json.dumps({"accepted": (r or {}).get("accepted"), "after_seq": before}, ensure_ascii=False))


if __name__ == "__main__":
    main()
