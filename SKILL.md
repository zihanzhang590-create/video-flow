---
name: video-flow
description: Muse 云端生成 + DSH 本地合成的视频工作流（v0.6 开源整理版）。Muse 负责脚本分镜、关键帧、图生视频/文生视频与配音文案；DSH 本地负责规格/英文提示词、素材落盘、ffmpeg 剪辑拼接、字幕烧录、封面截取与验收回报。附英文五段式视频提示词细化模板（docs/prompt-template.md）。
---

# video-flow（v0.6 开源整理版）

> 状态：v0.6 开源整理版（2026-12-17：新视频提示词统一改为**英文五段式**，增补英文完整样例；README 扩写为详细项目介绍）。付费与对外发布一律先问用户（Owner）本人；文中未定项标 `[TBD]`；2026-12-16 冒烟单已实测回填交付通道与验收工具。

## 1. 定位与分工

| 角色 | 负责什么 |
|---|---|
| 用户（Owner） | 需求所有者与预算所有者；确认付费、额度、对外发布、批量门槛、换模型/区域 |
| Muse（云端） | 脚本与分镜、关键帧生图、图生视频/文生视频（单条约 10 秒）、配音文案；交付视频片段与回报字段 |
| DSH 本地侧（主会话） | 接单、规格卡/分镜表、派单、素材落盘、ffmpeg 剪辑拼接、字幕烧录、封面截取、验收回报、manifest |

原则：

- 分镜表与规格卡是唯一依据；缺项标 `[TBD]`，不自行猜测关键规格。
- 单条生成视频默认约 10 秒，长片按镜头拆单；先出关键帧/锚点镜头确认，再批量生成。
- 成片字幕与中文标题由 DSH 本地用 ffmpeg 烧录，生成片段默认不带字，避免二次压制损坏。
- 所有派单、交付、验收都在 Muse 专用会话留痕，不只靠口头约定。

## 2. 通信通道（沿用 image-flow）

- **桥接会话**：通过环境变量 `MUSE_SESSION_ID` 指定（本地代理与 Muse 约定的会话 ID，属于私有配置，不写进仓库、文档或 manifest 示例）。
- **派单前缀**：`【MUSE 视频派单 job=<job-id>】`；桥接会话里的本地助手看到该前缀只回一句回执，不出图、不剪片、不调用工具。
- **交付前缀**：`【MUSE 视频交付 job=<job-id>】`，附：各片段实际时长/分辨率/帧率、模型或工具、耗时、是否带音频、备注，以及成片/片段的交付方式。
- **验收前缀**：`【DSH 验收回报 job=<job-id>】`，由本地侧帖回桥接会话供 Muse 读取。
- **素材交付方式（2026-12-16 冒烟单实测）**：Muse 用 DSH 原始字节上传路由 `POST /api/session/uploadFileBinary?sessionId=<会话ID>&name=<文件名>`（`Content-Type: application/octet-stream`，body 为文件原始字节）绑定桥接会话，取得响应 `value.receiptId`；再在 `session/prompt` 中用 `{"type":"file","receiptId":"<receiptId>"}` 内容块回帖。DSH 主会话从会话附件存储取回原字节，落盘到 `outputs/<job>/raw/clips/` 并核对 `sha256` 与 `bytes`。备选通道：可下载 URL，由 DSH 本地下载。
- 附件/事件取回、换 Cookie 等细节见 `tools/dsh_api.py`（环境变量 `DSH_API_BASE` / `DSH_LAUNCH_TOKEN` / `DSH_WEB_URL_FILE`）；涉及 launch token/Cookie 的操作只由本地侧执行，不写入文档产物。

## 3. 派单格式（在 image-flow 基础上增加视频字段）

| 字段 | 必填 | 说明 |
|---|---|---|
| job | 是 | 任务号，`YYYY-MM-DD_<slug>_<两位序号>`；重出加 `_v2` |
| 目标 | 是 | 这支视频要解决什么问题（如「文章预告短片」「产品 15 秒展示」） |
| 用途 | 是 | 封面视频 / 社交短片 / 产品展示 / 测试等 |
| 总时长 / 单镜头时长 | 是 | 总时长（秒）；每个镜头时长，单条生成约 10 秒以内 |
| 画幅 / 分辨率 / 帧率 | 是 | 如 16:9 1920×1080 30fps、9:16 1080×1920 30fps；Muse 交付时回报实际值 |
| 镜头数 / 张数 | 是 | 几个镜头、每个镜头几条备选 |
| 画面描述 / 分镜 | 是 | 逐镜头写主体、场景、动作、构图、光线；或 `storyboard.md` 附件 |
| 风格锚点 | 是 | 风格词、参考作品、色彩、系列一致性要求 |
| 镜头运动 | 是 | 每镜头运镜：固定 / 推 / 拉 / 摇 / 移 / 跟随 / 手持等；无运镜写 `static` |
| 参考图 / 关键帧 | 否 | 图生视频/改图的参考图路径，或要求先出的关键帧 |
| 配音文案 | 否 | 口播/旁白逐字稿、音色与语速要求；默认 `none` |
| 字幕要求 | 否 | 语言、逐字文本、断句、样式（字号/描边/位置）、烧录还是仅出 SRT；默认无字幕 |
| 音乐 / 音效 | 否 | BGM 和音效要求、是否带原声、音量 |
| 文字/标题 | 否 | 片头片尾、角标、标题文字与位置；默认 `none` |
| 截止时间 | 是 | 含时区或相对时长 |
| 预算上限 | 是 | 按用户（Owner）与生成方的约定；注明额度/积分口径或以 Muse 回报为准 |
| revision | 否 | 重出版本号，默认 1 |

派单示例（YAML）：

```yaml
job: 2026-12-17_teaser_01
goal: 为文章生成 15 秒预告短片
usage: 社交短片
duration: {total_sec: 15, per_shot_sec: [5, 5, 5]}
format: {ratio: "9:16", resolution: "1080x1920", fps: 30}
shots: 3
storyboard:
  - shot: 1
    desc: 清晨窗台，橘猫伸懒腰，镜头缓慢推近
    camera_motion: slow_push_in
  - shot: 2
    desc: 窗外初雪飘落，镜头固定
    camera_motion: static
  - shot: 3
    desc: 热可可冒热气特写，镜头轻摇
    camera_motion: slow_pan
style_anchor: 温暖治愈的日系插画、柔和自然光、低饱和
reference_images: []
voiceover: "冬天来了，窗台上的小家伙等到了第一场雪。"
subtitles: {language: zh-CN, text: "来自口播稿", style: "白字黑描边，底部居中", burn_in: true}
music: "轻钢琴，音量 -18dB，原声 -12dB"
text: none
deadline: 2026-12-18 18:00 +08:00
budget_limit_credit: "[TBD]"
```

## 4. 规格决策规则

- 画幅：横屏短片/文章预告 16:9；短视频/手机端 9:16；方形社媒 1:1；默认分辨率 1080p 档，由 Muse 回报实际值。
- 时长：单条生成约 10 秒；总时长 = 各镜头时长之和（含转场）。需要更长时先拆镜头，不要求单条超长生成。
- 镜头：成套任务先出关键帧或 1 个锚点镜头，确认风格后再按镜头批量生成；同系列共用风格锚点。
- 运镜：每个镜头只写一个主要运镜，避免叠加复杂运动；无要求写 `static`。
- 字幕：默认由 DSH 本地根据最终文案/口播稿生成 `subtitles.srt` 并用 ffmpeg 烧录；需要精确断句时派单方给逐句时间码或文本。
- 声音：默认目标 MP4 为 H.264 + AAC、`yuv420p`；有配音/BGM 时在派单里写明音量与是否保留原声。
- 生成片段默认不带文字、水印、logo；确需画面内文字时逐字给出并注明位置。

## 4.1 视频提示词模板：英文五段式细化（English-first）

写任何视频镜头的提示词（题材、时长、机位、镜头数都按你的片子来）时，**新提示词统一用英文**写给生成方，按以下五段式格式写。**要学的是样例「细化到可执行」的写法**：镜头怎么动、场景具体到哪条街、每一段时间里发生什么、材质是什么质地、声音由哪些组成、明确不要什么。完整英文模板与填空句式见 [`docs/prompt-template.md`](docs/prompt-template.md)，英文完整样例见 [`examples/prompt-plateau-waterfall-drone.md`](examples/prompt-plateau-waterfall-drone.md)；中文原样例 [`examples/prompt-live-action-wuzhen.md`](examples/prompt-live-action-wuzhen.md) 保留用于对照细化程度（样例恰好是约 10 秒单次连续手持，不是模板的硬性要求）。

```text
<THEME / LOCATION> — <TIME / ATMOSPHERE>
<VIDEO TYPE> / <DURATION> / <SHOOTING METHOD>

A cinematic <DURATION>, <ASPECT RATIO>, <FPS>, photorealistic <LIVE-ACTION / DOCUMENTARY / AERIAL> video —
one continuous unbroken shot, no cuts, no scene changes, no transitions, <CAMERA PERSPECTIVE>.

01 CAMERA & MOTION
02 SETTING & TIME
03 SHOT PATH & TIMELINE
04 PHOTOREALISM & TEXTURE
05 AUDIO
CONSTRAINTS   # optional global exclusions
```

细化规则（按你的片子取舍，不硬套样例的 10 秒 / 一镜到底 / 手持）：

- **01 CAMERA & MOTION**：写清时长与速度（real-time / slow motion / time-lapse）、拍摄方式（single continuous handheld / multi-shot / fixed camera / ……）、机位与运镜路径、运动质感（breathing, natural sway, gentle steps, stabilized glide……）、起止点与明确的禁止项（no meaningless freeze, no slideshow, no sudden turn, no cut, no CGI……按实际拍法写）；写明视差关系：foreground elements slide past the lens、distant reference grows larger or falls into soft focus、ground/water flows backward beneath the camera——这是「镜头真的在动」的证据。
- **02 SETTING & TIME**：先钉死具体地点（「The exact location is X, not a generic Y」），再写时间/天气/环境状态（water ripples and reflections、thin mist and moisture、snow/rain/light）与材质做旧原因（rain soaking, stains, wear, snow）；光线写清方向、色温、对比（如 soft overcast morning light / warm low golden side-backlight）并写否定清单（no postcard saturation, no HDR, no beauty smoothing, no over-sharpening）。
- **03 SHOT PATH & TIMELINE**：按实际时长与节奏切时间段（10 秒可切 4–7 段，5 秒可切 2–3 段，多镜头按镜头写，段数与秒数不硬套）；每段写清镜头在哪 / 怎么动、出现什么、主体在做什么（动作要写过程：oar enters and leaves the water、weight shifts、cloth moves in the wind，不写静止道具）、前景 / 背景的相对运动与视差、细节质感；每段一个注意焦点，段落之间写清衔接（decelerate / turn / cut / stop），覆盖完整时长。
- **04 PHOTOREALISM & TEXTURE**：用「Real A, real B, real C...」句式逐项对齐材质与光学细节（Fresnel reflection、fine ripples、thin mist、wood grain、roof tiles、fabric fibers、skin pores and hand texture……）；道具做旧（old paint, scuffs, creases, frayed edges, slight translucency）；画质（subtle natural film grain、low saturation、soft shadows）；层次（not a flat texture map）；结构（stable perspective, no warping or melting）。
- **05 AUDIO**：穷举环境声 / 音效元素并限定范围（「Natural ambient sound only: ...」「No music, no voice-over, no exaggerated sound effects」）；需要 BGM / 旁白时写明声音设计与音量。
- **CONSTRAINTS**（可选）：集中放全局禁止项，如 no text, no subtitles, no watermarks, no logos, no extra cuts, no AI-smooth morphing。
- **换主题不换格式**：替换各段的地点 / 前景 / 远景 / 事件 / 材质 / 声音即可，五段格式、英文与细化程度保持；派单时把填好的全文放进该镜头的 `storyboard.md`（或 `spec.json` 的 `storyboard[].desc`）；画面文字默认 `none`，需要时逐字给出。

## 5. 预算与审批门槛

以下情况必须先问用户（Owner）本人，确认后才执行：

| 门槛 | 触发条件 |
|---|---|
| 付费 | 任何付费生成、额度不足或需额外充值 |
| 批量 | 单批 >4 个生成镜头或总时长 >60 秒（默认门槛，`[TBD：待用户确认]`） |
| 模型/区域 | 要求换模型、切区域或改用备选引擎 |
| 金额 | 预计消耗超过本单 `budget_limit_credit` |
| 敏感 | 使用密钥/Cookie、产生付费、对外发布 |
| 发布 | 任何对外发布动作（平台上传、定时发布等） |

派单内、预算内、不触门槛的小单可按派单直接执行，并在 manifest 记录 Muse 回报的实际消耗；未回报记 `null`。

## 6. 执行流程

1. **接单**：用户给需求 → DSH 主会话整理规格卡与分镜表；缺项标 `[TBD]`，影响生成的缺项先确认。
2. **规格卡**：写 `outputs/<job>/spec.json`；逐镜头写 `storyboard.md`（视频提示词按 §4.1 / `docs/prompt-template.md` 的五段式结构与细化要求写）。
3. **审批**：命中第 5 节门槛的先向用户确认，记录 `budget_confirmed_by`。
4. **派单**：本地主会话把 `【MUSE 视频派单 job=...】` 帖到桥接会话并等待交付（可用 `tools/dispatch_job.py`）。
5. **Muse 生成**：脚本分镜 → 关键帧/锚点镜头 → 图生视频或文生视频 → 配音文案（及约定由 Muse 交付的音频）→ 回帖 `【MUSE 视频交付 job=...】`，给可下载 URL 或附件 + 回报字段。
6. **落盘**：本地主会话取回素材，核对 `sha256`，用 `ffprobe`（不可用时用 `ffmpeg -i`/解码统计）读时长/分辨率/帧率/编码/音轨，存入 `outputs/<job>/raw/clips/`。
7. **剪辑**：按 `edit.json` 用 ffmpeg 做裁切、拼接、转场、音量混合、字幕烧录，输出 `final/<job>.mp4`。
8. **封面**：按指定时间点截取一帧存 `cover.jpg`（默认取片头后 1 秒或指定时间）。
9. **验收**：逐项核对第 8 节标准；不通过标 `rejected` 并派重出（revision+1），原素材保留。
10. **记录与回报**：写 `manifest.json`，按第 9 节格式回报用户，并把同一摘要帖回桥接会话。

## 7. 输出目录与 manifest

```
outputs/<job>/
  spec.json                # 规格卡
  storyboard.md            # 分镜表（逐镜头）
  prompt.md                # 最终使用的 prompt 与风格说明
  edit.json                # 剪辑计划（镜头顺序、裁切、转场、音量、字幕、封面时间点）
  subtitles.srt            # 字幕（如需要）
  raw/
    clips/01.mp4 …         # Muse 交付的生成片段
    keyframes/01.png …     # 关键帧/参考图
    audio/voiceover.mp3 …  # 配音/BGM（如有）
  final/<job>.mp4          # 成片
  cover.jpg                # 封面帧
  manifest.json            # 结果、交付与账单记录
```

`manifest.json`（schema 草案 v0.1）：

```json
{
  "schema_version": "0.1",
  "job": "2026-12-17_teaser_01",
  "requester": "owner | muse | dsh",
  "created_at": "2026-12-17T10:00:00+08:00",
  "spec": {
    "goal": "...", "usage": "社交短片",
    "duration_total_sec": 15,
    "format": { "ratio": "9:16", "resolution": "1080x1920", "fps": 30 },
    "shots": 3, "style_anchor": "...",
    "camera_motion": ["slow_push_in", "static", "slow_pan"],
    "voiceover": "...", "subtitles": { "language": "zh-CN", "burn_in": true },
    "text": "none"
  },
  "generator": "muse",
  "engine": "muse-cloud",
  "revision": 1,
  "delivery": {
    "channel": "dsh-session",
    "session_id": "[MUSE_SESSION_ID]",
    "via": "url | file-part",
    "delivered_at": "2026-12-17T10:30:00+08:00",
    "muse_report": { "model": null, "elapsed": null, "notes": "..." }
  },
  "raw_clips": [
    {
      "index": 1,
      "shot": 1,
      "path": "outputs/2026-12-17_teaser_01/raw/clips/01.mp4",
      "sha256": "[SHA256]",
      "width": 1080,
      "height": 1920,
      "fps": 30,
      "duration_sec": 5.0,
      "video_codec": "h264",
      "audio_codec": null
    }
  ],
  "edit": {
    "engine": "ffmpeg",
    "operations": ["concat", "mix_audio", "burn_subtitles"],
    "final": {
      "path": "outputs/2026-12-17_teaser_01/final/2026-12-17_teaser_01.mp4",
      "sha256": "[SHA256]",
      "width": 1080,
      "height": 1920,
      "fps": 30,
      "duration_sec": 15.0,
      "container": "mp4",
      "video_codec": "h264",
      "audio_codec": "aac",
      "subtitles_burned": true
    }
  },
  "cover": { "path": "outputs/2026-12-17_teaser_01/cover.jpg", "time_sec": 1.0 },
  "credit_total": null,
  "budget_limit_credit": null,
  "budget_confirmed_by": null,
  "status": "accepted | partially_accepted | rejected | blocked",
  "acceptance_notes": "..."
}
```

记录规则：

- `model`/`credit` 等以 Muse 交付回报为准，未回报记 `null` 并备注，不编造。
- 不在任何产物中写入密钥、Cookie、Token 或账号凭据。
- 重出保留原片段与旧成片，在 manifest 中记录 `replaces` / `revision`。
- 时长、分辨率、帧率、编码均以 `ffprobe` 实测为准，不直接抄回报值。

## 8. 验收标准

逐项检查，任一项明确不符即标 `rejected` 并写原因：

- **文件**：成片可播放，容器/编码符合约定（默认 MP4、H.264、AAC、yuv420p），无损坏。
- **规格**：总时长、分辨率、帧率、画幅与派单一致（或差异已记录并经派单方认可）。
- **画面**：镜头顺序、主体、动作、风格、运镜符合分镜；镜头一致，无明显畸形、闪烁、跳帧、黑帧、穿帮。
- **声音**：有配音/BGM 时音轨存在、无爆音/截断，音量符合约定，配音与画面/字幕基本对齐。
- **字幕/文字**：文本与派单逐字一致，无错字、乱码、溢出画面或遮挡主体；烧录位置与样式正确。
- **封面**：已截取且画面清晰、非黑帧，时间点符合约定。
- **合规项**：无水印/logo/多余文字（派单要求除外）；实际消耗未超过 `budget_limit_credit`（按 Muse 回报）。

验收结论固定三段：通过项 / 问题项 / 建议（重出某镜头、改剪辑、调字幕或退回派单方）。

## 9. 回报格式

```
【DSH 验收回报 job=<job>】
状态: accepted / partially_accepted / rejected / blocked
路径:
  - outputs/<job>/spec.json
  - outputs/<job>/storyboard.md
  - outputs/<job>/edit.json
  - outputs/<job>/manifest.json
  - outputs/<job>/final/<job>.mp4
  - outputs/<job>/cover.jpg
交付方: muse（云端视频生成）
实测: 1080x1920 @30fps, 15.0s, h264/aac, subtitles_burned=true
账单/回报: model=<...> credit=<...>/上限 <...>（Muse 未回报则写 未回报）
验收: 通过项（...）；问题项（...）；建议（...）
待确认: <无 / 需要用户确认的事项>
```

## 10. 待确认 / 待办

- [x] **视频交付通道**：2026-12-16 冒烟单实测通过：`POST /api/session/uploadFileBinary` 原始字节上传 → `value.receiptId` → `session/prompt` 的 `{"type":"file","receiptId":"..."}` 内容块；5.7MB MP4 文件成功落盘并校验 sha256。
- [ ] **Muse 视频能力边界**：可用模型、单条最大时长、支持的分辨率/帧率/画幅、是否原生带音频、片段格式、耗时与计费口径（待各生成方实测回报）。
- [ ] **TTS 分工**：Muse 只给配音文案时，配音音频由哪方生成、用什么音色，需在派单字段中固定。
- [ ] **ffmpeg**：本机 `PATH` 未找到 `ffmpeg`/`ffprobe`（2026-12-16 检查）；验收时使用 `imageio_ffmpeg` 自带的 `ffmpeg 9.0.2`。搭建剪辑环节前需确认固定安装位置或由用户确认安装。
- [ ] **批量门槛**：单批 >4 个镜头 / 总时长 >60 秒的阈值待用户确认。
- [ ] **本地素材库**：BGM/音效/字体/字幕样式的位置与授权范围。
- [x] **冒烟单**：`2026-12-16_video_smoke_01`（橘猫看初雪，960x960/10.0s/24fps/H.264+AAC，约 5.7MB）已 accepted，产物见 `outputs/2026-12-16_video_smoke_01/manifest.json`。

## 11. 隐私与配置

- 所有本机路径、会话 ID、Token、Cookie、账号信息只通过环境变量或本机文件提供，不写入仓库与产物：`MUSE_SESSION_ID`（桥接会话）、`DSH_API_BASE`（默认 `http://127.0.0.1:3080`）、`DSH_LAUNCH_TOKEN` / `DSH_WEB_URL_FILE`（换取本地 API Cookie）、`MUSE_DELIVERY_MARK`（交付前缀，默认 `【MUSE 视频交付`）。
- `outputs/` 属于运行产物，已在 `.gitignore` 中忽略；对外分享前先跑一遍脱敏关键词检查，确认 manifest / delivery 文本里不含私有会话 ID 或本机路径。
- 生成片段与成片可能包含账号水印或平台标识时，应在验收项中注明来源并避免把带个人信息的素材公开发布。

---
版本：v0.6（2026-12-17 开源整理版；视频提示词统一英文五段式：CAMERA & MOTION / SETTING & TIME / SHOT PATH & TIMELINE / PHOTOREALISM & TEXTURE / AUDIO，不限题材、时长与机位；附英文完整样例；README 详细化）。
