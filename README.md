# video-flow

> **双代理视频工作流**：本地代理接单、分镜规格、派单、落盘、ffmpeg 验收、归档；生成代理负责脚本分镜、关键帧与视频生成。全程在会话里留痕，结果带 sha256、可追溯。

![video-flow 社交预览](docs/social-preview.png)

![License](https://img.shields.io/badge/license-MIT-green.svg) ![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![Workflow](https://img.shields.io/badge/workflow-dispatch%20--%3E%20QA%20--%3E%20archive-7c3aed) ![Status](https://img.shields.io/badge/status-v0.3-0ea5e9)

A spec-first, two-agent workflow for AI video generation: a local agent writes the spec card and storyboard, dispatches the job over a bridge session, collects delivered clips, runs ffmpeg-based QA, and archives a hash-traceable manifest.

**姊妹项目**：[image-flow — 双代理生图工作流](https://github.com/zihanzhang590-create/image-flow)

## 目录

- [它解决什么](#它解决什么)
- [亮点](#亮点)
- [工作流](#工作流)
- [快速开始](#快速开始)
- [规格卡字段](#规格卡字段)
- [产物结构与 manifest](#产物结构与-manifest)
- [隐私与安全](#隐私与安全)
- [设计边界](#设计边界)
- [License](#license)

## 它解决什么

让「要视频的代理」和「会生成视频的代理」通过一个**桥接会话**稳定协作：

1. 本地代理把需求写成**规格卡**（目标、用途、时长、画幅、分镜、风格锚点、字幕、预算）。
2. 生成方按分镜与规格出关键帧/片段，回帖交付（file 附件或可下载 URL）并回报实际参数。
3. 本地代理取回片段、核对 `sha256`、用 ffmpeg 验收（时长/分辨率/帧率/编码/音轨/黑帧/响度/字幕），生成 `manifest.json`。
4. 不合格就带着原因和 `revision+1` 重派，原片段保留。

## 亮点

| | 亮点 | 说明 |
|---|---|---|
| 🧾 | **规格先行** | 需求先落到 `spec.json` 与逐镜头 `storyboard.md`，缺项显式标记 `[TBD]`，不靠对话猜测 |
| 🧭 | **分工清晰** | 本地代理管文件、剪辑、校验与验收；生成代理专注分镜、关键帧与视频生成 |
| 🎬 | **单条短镜头** | 单条生成默认约 10 秒，长片按镜头拆单；先出关键帧/锚点镜头确认风格再批量生成 |
| 🎞️ | **本地合成字幕** | 字幕与标题由本地 ffmpeg 烧录，生成片段默认不带字，避免二次压制损坏 |
| 🧪 | **验收闭环** | 逐项核对规格、画面、声音、字幕、封面，`accepted / rejected / pending` 留痕 |
| 📦 | **可追溯产物** | 每个片段与成片记录 sha256、字节数、宽高、帧率、时长与编码 |
| 🔐 | **隐私内建** | 会话 ID、Token、Cookie、本机路径一律走环境变量，不写入仓库与产物 |

## 工作流

```mermaid
flowchart LR
    A[需求] --> B[规格卡 spec.json<br/>分镜 storyboard.md]
    B --> C{审批门槛?<br/>付费/批量/换模型/发布}
    C -- 命中 --> O[先问用户 Owner 确认]
    C -- 未命中 --> D[派单到桥接会话<br/>【MUSE 视频派单】]
    D --> E[生成方: 分镜→关键帧→视频片段]
    E --> F[【MUSE 视频交付】<br/>file 附件或 URL + 回报]
    F --> G[本地落盘 raw/clips<br/>核对 sha256 / bytes]
    G --> H[ffmpeg 剪辑与验收<br/>时长/画幅/音轨/字幕/封面]
    H --> I[manifest.json + 验收回报]
    I --> J{通过?}
    J -- 否 --> K[revision+1 重派<br/>保留原片段]
    J -- 是 --> L[归档交付]
```

## 快速开始

```bash
# 依赖：Python 3.9+、requests；ffmpeg/ffprobe 可选（验收建议安装）
pip install -r tools/requirements.txt

# 环境变量（按需设置，均不写入仓库）
# MUSE_SESSION_ID       桥接会话 ID（本地代理与生成方约定）
# DSH_API_BASE          本地 DSH API 地址（默认 http://127.0.0.1:3080）
# DSH_LAUNCH_TOKEN      DSH 启动 token（或用 DSH_WEB_URL_FILE 指向含登录 URL 的文件）
# MUSE_DELIVERY_MARK    交付消息前缀（默认 【MUSE 视频交付）
```

### 1. 写规格卡

```bash
mkdir -p outputs/2026-12-17_teaser_01
cp examples/spec.example.json outputs/2026-12-17_teaser_01/spec.json
# 按需修改 spec.json 里的 job / goal / duration / format / storyboard 等字段
```

### 2. 派单

```bash
# 只生成 outputs/<job>/dispatch.txt，不发送
python tools/dispatch_job.py 2026-12-17_teaser_01 --dry-run

# 真正投递到桥接会话，记下输出的 after_seq
python tools/dispatch_job.py 2026-12-17_teaser_01
```

### 3. 等交付并取回片段

```bash
# 命中后把 file 附件从 DSH 附件库复制到 outputs/<job>/raw/clips/，核对 sha256 与字节数
python tools/wait_muse.py 2026-12-17_teaser_01 <after_seq> 180 8
```

### 4. 验收并归档

```bash
# 生成 manifest.json（sha256 / bytes；有 ffprobe 时自动补宽高/帧率/时长/编码）
python tools/finalize_job.py 2026-12-17_teaser_01

# 逐项验收后编辑 manifest.json：填 acceptance_notes、status、交付回报字段
```

## 规格卡字段

| 字段 | 必填 | 说明 |
|---|---|---|
| `job` | 是 | 任务号，`YYYY-MM-DD_<slug>_<两位序号>`；重出加 `_v2` |
| `goal` / `usage` | 是 | 要解决的问题与用途（封面视频 / 社交短片 / 产品展示 / 测试） |
| `duration` | 是 | `total_sec` 总时长、`per_shot_sec` 每镜头时长（单条生成约 10 秒以内） |
| `format` | 是 | `ratio` 画幅、`resolution` 分辨率、`fps` 帧率 |
| `shots` / `storyboard` | 是 | 镜头数与逐镜头描述（主体、场景、动作、构图、光线）与运镜 |
| `style_anchor` | 是 | 风格词、参考作品、色彩、系列一致性要求 |
| `reference_images` | 否 | 参考图 / 关键帧路径 |
| `voiceover` | 否 | 口播/旁白逐字稿；默认 `none` |
| `subtitles` | 否 | 语言、逐字文本、断句、样式、是否烧录 |
| `music` / `text` | 否 | BGM 与音效要求（音量）、片头片尾/标题文字 |
| `deadline` / `budget_limit_credit` | 是 | 截止时间与预算上限（按 Owner 与生成方约定） |
| `revision` | 否 | 重出版本号，默认 1 |

## 产物结构与 manifest

```
outputs/<job>/
  spec.json                # 规格卡
  storyboard.md            # 分镜表（逐镜头）
  prompt.md                # 最终使用的 prompt 与风格说明
  edit.json                # 剪辑计划（镜头顺序、裁切、转场、音量、字幕、封面时间点）
  subtitles.srt            # 字幕（如需要）
  raw/
    clips/01.mp4 …         # 生成方交付的生成片段
    keyframes/01.png …     # 关键帧/参考图
    audio/voiceover.mp3 …  # 配音/BGM（如有）
  final/<job>.mp4          # 成片
  cover.jpg                # 封面帧
  manifest.json            # 结果、交付与账单记录
```

`manifest.json` 记录 `spec`、`delivery`（渠道/交付方式/回报）、`raw_clips[]`（sha256、宽高、帧率、时长、编码、字节数）、`edit.final`、`cover`、`credit_total`、`budget_limit_credit`、`status`、`acceptance_notes`。完整示例见 [`examples/manifest.example.json`](examples/manifest.example.json)。

完整字段定义、预算门槛、验收标准与回报格式见 [`SKILL.md`](SKILL.md)。

## 冒烟样例

`docs/` 下是 2026-12-16 冒烟单（橘猫看初雪，960×960 / 10.0s / 24fps / H.264+AAC）的公开素材：

- [`docs/preview-smoke.mp4`](docs/preview-smoke.mp4) — 冒烟成片（约 5.7 MB）
- [`docs/preview-smoke-cover.jpg`](docs/preview-smoke-cover.jpg) — 封面帧
- [`docs/contact-sheet.jpg`](docs/contact-sheet.jpg) — 6 帧验收拼图

## 隐私与安全

- 仓库不包含任何本机路径、会话 ID、Token、Cookie、邮箱、QQ 或姓名。
- 私有配置全部通过环境变量提供：`MUSE_SESSION_ID`、`DSH_API_BASE`、`DSH_LAUNCH_TOKEN`、`DSH_WEB_URL_FILE`、`MUSE_DELIVERY_MARK`。
- 运行产物目录 `outputs/` 与 `.delivery_meta.json`、`delivery.txt`、`dispatch.txt`、`.env*` 已列入 `.gitignore`。
- 提交前可自行跑一遍关键词扫描，确认没有把私有会话 ID 或本机路径带进仓库。
- 涉及密钥/Cookie、付费、额度、对外发布、批量超门槛的动作，一律先问用户（Owner）本人。

## 设计边界

- 本仓库提供流程规范与本地脚本，不内置视频生成模型；生成由外部生成方（如云端 agent）完成。
- 本地 `dispatch_job.py` / `wait_muse.py` / `finalize_job.py` 面向 DSH（DeepSeek Harness）本地网关协议，其他网关可按 `SKILL.md` 的派单/交付/验收格式适配。
- ffmpeg 不在 `PATH` 时，`finalize_job.py` 仍会计算 sha256 与字节数，媒体参数留空待验收时补全。

## License

[MIT](LICENSE)
