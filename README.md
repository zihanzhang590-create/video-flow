# video-flow

> **把一句话变成一支可验收、可追溯的 AI 视频。**

**双代理视频工作流**：本地代理把需求写成规格与分镜、派单、取回片段、跑 ffmpeg 验收并归档；生成代理专注分镜、关键帧与视频生成。每一步都在桥接会话里留痕，每个片段与成片都带 `sha256`。

A spec-first, two-agent workflow for AI video generation — a local agent owns specs, files, QA and archives; a generation agent owns storyboards, keyframes and clips.

![video-flow 社交预览](docs/social-preview.png)

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Workflow](https://img.shields.io/badge/Workflow-spec%20--%3E%20dispatch%20--%3E%20QA%20--%3E%20archive-7c3aed)](#工作流)
[![Status](https://img.shields.io/badge/Status-v0.5-0ea5e9)](#)

**姊妹项目**：[image-flow — 双代理生图工作流](https://github.com/zihanzhang590-create/image-flow)

## 目录

- [它解决什么](#它解决什么)
- [亮点](#亮点)
- [工作流](#工作流)
- [快速开始](#快速开始)
- [规格卡字段](#规格卡字段)
- [视频提示词模板：五段式细化](#视频提示词模板五段式细化)
- [产物结构与 manifest](#产物结构与-manifest)
- [冒烟样例](#冒烟样例)
- [隐私与安全](#隐私与安全)
- [设计边界](#设计边界)
- [License](#license)

## 它解决什么

AI 视频真正麻烦的地方，不是生成一条十秒片段，而是把一句话稳定地变成**多镜头、可验收、能回滚**的成片：需求散在聊天里、参数对不上、文件收不到、版本找不回。

`video-flow` 把这件事拆成两个角色和一个桥接会话：

- **本地代理（DSH 侧）**：写规格卡 `spec.json` 与逐镜头 `storyboard.md`，派单，回收片段，核对 `sha256` 与字节数，跑 ffmpeg 验收，整理 `manifest.json`。
- **生成代理（云端）**：按分镜和规格生成关键帧与视频片段，在会话里回帖交付（文件附件或可下载 URL），回报实际时长、分辨率、帧率、模型、耗时与音轨情况。
- **共同约定**：规格卡是唯一依据，缺项显式标 `[TBD]`；不合格就带着原因用 `revision+1` 重派，原片段保留；所有关键动作在会话里留痕。

> 适合：想把 AI 视频接进代理工作流、需要多镜头协作和可追溯交付的个人与团队。

## 亮点

| | 亮点 | 你能得到什么 |
|---|---|---|
| 🧾 | **规格先行** | 需求先落到 `spec.json` 和逐镜头 `storyboard.md`；缺项标 `[TBD]`，不靠对话记忆 |
| 🧭 | **两个代理，各干擅长的** | 本地管文件、剪辑与验收；云端专注分镜、关键帧与视频生成 |
| 🎬 | **镜头化生产** | 单条生成默认约 10 秒，长片按镜头拆单；先确认关键帧/锚点镜头，再批量生成 |
| 🧑‍🤝‍🧑 | **视频提示词细化模板** | 五段式（拍摄与运动 / 场景与时间 / 时间轴 / 真实质感 / 声音）：像样例一样细化到可执行，不限题材、时长与机位，附完整样例 |
| 🎞️ | **本地字幕与合成** | 字幕与标题由本地 ffmpeg 烧录；生成片段默认不带字，避免二次压制损坏 |
| 🧪 | **验收有清单** | 时长、画幅、帧率、编码、音轨、黑帧、响度、字幕逐项核对，结果留 `accepted / rejected / pending` |
| 📦 | **交付可追溯** | 原始片段与成片记录 `sha256`、字节数；有 `ffprobe` 时自动补宽高、帧率、时长与编码 |
| 🔐 | **隐私内建** | 会话 ID、Token、Cookie 与本机路径全部走环境变量，不写入仓库与产物 |

## 工作流

```mermaid
flowchart LR
    A[需求] --> B[规格卡 spec.json<br/>分镜 storyboard.md]
    B --> C{付费 / 批量 / 换模型 / 发布?}
    C -- 命中 --> O[先问 Owner 确认]
    C -- 未命中 --> D[派单到桥接会话<br/>【MUSE 视频派单】]
    D --> E[生成方：分镜 → 关键帧 → 视频片段]
    E --> F[交付【MUSE 视频交付】<br/>file 附件或 URL + 实际参数回报]
    F --> G[wait_muse.py 取回<br/>核对 sha256 / bytes]
    G --> H[本地 ffmpeg 剪辑与验收<br/>时长 / 画幅 / 音轨 / 字幕 / 封面]
    H --> I[finalize_job.py<br/>manifest.json 初稿]
    I --> J{验收通过?}
    J -- 否 --> K[revision+1 重派<br/>保留原片段]
    K --> D
    J -- 是 --> L[归档交付<br/>回帖【DSH 验收回报】]
```

**一次完整任务：**

1. **写规格**：填好 `spec.json` 和分镜，明确画幅、时长、风格锚点、字幕与预算上限。
2. **派单**：`dispatch_job.py` 生成 `【MUSE 视频派单 job=...】` 并投递到桥接会话；涉及付费、批量、换模型或对外发布时，先拿到 Owner 确认。
3. **生成与交付**：生成方按分镜出片，回帖 `【MUSE 视频交付 job=...】`，附文件附件或可下载 URL，并回报实际参数。
4. **取回与验货**：`wait_muse.py` 取回附件并校验 `sha256`；本地代理按 `SKILL.md` 清单用 ffmpeg 验收，`finalize_job.py` 汇总 manifest。
5. **通过或重派**：通过则归档并把验收回报帖回会话；不通过则带原因 `revision+1`，原片段保留。

## 快速开始

**依赖**：Python 3.9+、`requests`；`ffmpeg` / `ffprobe` 可选（验收建议安装，`finalize_job.py` 检测到 `ffprobe` 时会自动补齐媒体参数）。

```bash
git clone https://github.com/zihanzhang590-create/video-flow.git
cd video-flow
pip install -r tools/requirements.txt
```

环境变量按需设置，**不要提交到仓库**：

| 变量 | 何时需要 | 说明 |
|---|---|---|
| `MUSE_SESSION_ID` | 派单 / 等待交付 | 本地代理与生成方约定的桥接会话 ID |
| `DSH_API_BASE` | 可选 | 本地 DSH API 地址，默认 `http://127.0.0.1:3080` |
| `DSH_LAUNCH_TOKEN` | 本地 API 需要认证时 | DSH 启动 token |
| `DSH_WEB_URL_FILE` | 用文件提供 token 时 | 含登录 URL 的文件，默认 `~/.dsh/web-url.txt` |
| `MUSE_DELIVERY_MARK` | 可选 | 交付消息前缀，默认 `【MUSE 视频交付` |

### 1. 写规格卡

```bash
mkdir -p outputs/2026-12-17_teaser_01
cp examples/spec.example.json outputs/2026-12-17_teaser_01/spec.json
# 按需修改 spec.json 里的 job / goal / duration / format / storyboard 等字段；
# 同目录补一份逐镜头 storyboard.md，写明主体、场景、动作、构图、光线与运镜。
# 每个镜头的视频提示词按 docs/prompt-template.md 的五段式细化模板写，完整样例见 examples/prompt-live-action-wuzhen.md。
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
# 参数：<job> <after_seq> [超时秒数=120] [轮询间隔秒数=8]
python tools/wait_muse.py 2026-12-17_teaser_01 <after_seq> 180 8
```

命中交付消息后，脚本把 `file` 附件从 DSH 附件库复制到 `outputs/<job>/raw/clips/`，逐一核对 `sha256` 与字节数；超时退出码为 `2`，并打印看到的新消息。若生成方交付的是可下载 URL，脚本会留下交付文本，片段由本地代理按 URL 下载，仍按同一套哈希规则校验。

### 4. 验收并归档

```bash
# 汇总 spec、交付文本、raw/clips 与 final/，写出 manifest.json 初稿
python tools/finalize_job.py 2026-12-17_teaser_01
```

`finalize_job.py` 负责 `sha256` / 字节数，并在 `ffprobe` 可用时补齐宽高、帧率、时长与编码。剪辑与 ffmpeg 验收按 [`SKILL.md`](SKILL.md) 的清单执行；完成后把 `acceptance_notes`、`status` 与交付回报字段填进 `manifest.json`，再把 `【DSH 验收回报 job=...】` 帖回桥接会话。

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
| `voiceover` | 否 | 口播 / 旁白逐字稿；默认 `none` |
| `subtitles` | 否 | 语言、逐字文本、断句、样式、是否烧录 |
| `music` / `text` | 否 | BGM 与音效要求（音量）、片头片尾 / 标题文字 |
| `deadline` / `budget_limit_credit` | 是 | 截止时间与预算上限（未定标 `[TBD]`，付费前由 Owner 确认） |
| `revision` | 否 | 重出版本号，默认 1 |

完整字段定义、审批门槛与验收标准见 [`SKILL.md`](SKILL.md)，可直接复制的起点见 [`examples/spec.example.json`](examples/spec.example.json)。

## 视频提示词模板：五段式细化

写任何视频镜头的提示词时，按 [`docs/prompt-template.md`](docs/prompt-template.md) 的五段式格式把提示词**细化到可执行**（完整样例见 [`examples/prompt-live-action-wuzhen.md`](examples/prompt-live-action-wuzhen.md)；样例只是恰好约 10 秒单次连续手持，模板不限题材、时长、机位与镜头数）。规则速览（全文见 [`SKILL.md` §4.1](SKILL.md)）：

| 段落 | 写什么 | 细化要点 |
|---|---|---|
| 01 拍摄与运动要求 | 时长与速度、拍摄方式、机位与运镜路径、运动质感、起止点 | 写清怎么动、动多快、带什么质感；写视差（前景掠过、远景随运动变化）；写明确禁止项（无意义静止 / 定格 / 幻灯片 / 突然转向 / 切镜 / CGI……按实际拍法取舍） |
| 02 场景与时间 | 具体地点、时间天气、环境状态、材质做旧原因、光线 | 先钉死地点（「是 X，不是泛泛的 Y」）；材质写做旧原因；光线写清方向 / 色温 / 对比并带否定清单（不要高饱和 / HDR / 过度锐化） |
| 03 镜头路径与时间轴 | 按实际时长与节奏切段，逐段写镜头与主体的动作过程 | 每段一个注意焦点；主体动作写过程（不是「经过」）；写清前景 / 背景相对运动与视差；衔接（减速 / 转向 / 切镜 / 停住）按你的设计来；覆盖完整时长 |
| 04 真实质感要求 | 「真实 A、真实 B…」材质与光学细节、道具做旧、画质 | 补胶片颗粒 / 阴影 / 低饱和；层次（不是贴图）；结构稳定（透视稳定、不扭曲不变形） |
| 05 声音 | 穷举环境声 / 音效并限定范围 | 写「只有……」与「不要音乐 / 旁白 / 音效夸张化」；需要 BGM / 旁白时写明声音设计与音量 |

用法：把填好的全文放进该镜头的 `storyboard.md`（或 `spec.json` 的 `storyboard[].desc`）；画面内文字默认 `none`，需要时在派单的「文字 / 标题」里逐字给出。换主题时保持五段格式与细化程度，替换地点、前景、远景、动作、材质与声音即可。

## 产物结构与 manifest

```text
outputs/<job>/
  spec.json                # 规格卡
  storyboard.md            # 分镜表（逐镜头）
  prompt.md                # 最终使用的 prompt 与风格说明
  edit.json                # 剪辑计划（镜头顺序、裁切、转场、音量、字幕、封面时间点）
  subtitles.srt            # 字幕（如需要）
  raw/
    clips/01.mp4 …         # 生成方交付的生成片段
    keyframes/01.png …     # 关键帧 / 参考图
    audio/voiceover.mp3 …  # 配音 / BGM（如有）
  final/<job>.mp4          # 成片
  cover.jpg                # 封面帧
  manifest.json            # 结果、交付与账单记录
```

`manifest.json` 记录 `spec`、`delivery`（渠道 / 交付方式 / 回报）、`raw_clips[]`（`sha256`、宽高、帧率、时长、编码、字节数）、`edit.final`、`cover`、`credit_total`、`budget_limit_credit`、`status` 与 `acceptance_notes`。完整示例见 [`examples/manifest.example.json`](examples/manifest.example.json)。

## 冒烟样例

`docs/` 下是 2026-12-16 冒烟单「橘猫看初雪」的公开素材，用来验证从云端交付到本地验收的整条链路：

| 项目 | 实测结果 |
|---|---|
| 规格 | 960×960 · 10.0s · 24fps |
| 编码 / 音轨 | H.264 High + AAC LC |
| 文件大小 | 约 5.7 MB（5,739,433 字节） |
| 验收状态 | `accepted`（240 帧可完整解码，无黑帧、无静音段、无文字水印） |
| 备注 | 音轨整体偏轻（-30.8 LUFS），不影响冒烟通过；正式发布前建议归一到约 -16 LUFS |

| 成片封面 | 6 帧验收拼图 |
|:---:|:---:|
| <img src="docs/preview-smoke-cover.jpg" width="340" alt="冒烟成片封面：橘猫围着黄围巾看初雪"> | <img src="docs/contact-sheet.jpg" width="510" alt="6 帧验收拼图"> |

- 🎬 [`docs/preview-smoke.mp4`](docs/preview-smoke.mp4) — 冒烟成片（约 5.7 MB；未做剪辑，final 为 raw 的逐字节副本）
- 🖼️ [`docs/preview-smoke-cover.jpg`](docs/preview-smoke-cover.jpg) — 封面帧（1.0s）
- 🧩 [`docs/contact-sheet.jpg`](docs/contact-sheet.jpg) — 6 帧验收拼图

## 隐私与安全

- 仓库不包含任何本机路径、会话 ID、Token、Cookie、真实姓名、联系方式或账号凭据。
- 私有配置全部通过环境变量提供：`MUSE_SESSION_ID`、`DSH_API_BASE`、`DSH_LAUNCH_TOKEN`、`DSH_WEB_URL_FILE`、`MUSE_DELIVERY_MARK`。
- 运行产物 `outputs/` 与 `.delivery_meta.json`、`delivery.txt`、`dispatch.txt`、`.env*` 已列入 `.gitignore`。
- 提交前可自行跑一遍关键词扫描，确认没有把私有会话 ID、本机路径或账号信息带进仓库。
- 涉及密钥 / Cookie、付费、额度、对外发布、批量超门槛的动作，一律先问用户（Owner）本人。

## 设计边界

- 本仓库提供**流程规范 + 三个本地辅助脚本**（派单、等待交付、生成 manifest 初稿），不内置视频生成模型；视频由外部生成方（如云端 agent）生成。
- 剪辑、字幕烧录与大部分验收是流程步骤，由本地代理按 [`SKILL.md`](SKILL.md) 执行，不是一键命令。
- 脚本面向 DSH（DeepSeek Harness）本地网关协议；其他网关可按 `SKILL.md` 的派单 / 交付 / 验收格式适配。
- `ffmpeg` / `ffprobe` 不在 `PATH` 时，`finalize_job.py` 仍会记录 `sha256` 与字节数，媒体参数留待验收时补全。

## License

[MIT](LICENSE)
