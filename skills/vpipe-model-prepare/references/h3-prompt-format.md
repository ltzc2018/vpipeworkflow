# 官方 MiniMax H3 提示词结构（`<Picture N>` 六段式）—— 2026-11-18 第 5 轮新建

> 最后更新：**2026-11-18 06:31**（第 5 轮夜间知识同步）
> 来源：**MiniMax 官方** `h3-prompt-writing` 技能（随 `tgo-app-dev/valtz` 的 `3rd-party/minimax-h3/` 分发）
> + 上游 vpipe 官方文档 `docs/MINIMAX-H3.md`（本地 build `33cda00` 自带）
> 用途：本实验室的 H3 流水线提示词**目前用的是 vpipe 自己的 `@ImageN` 简写**，
> 与 MiniMax 官方的 `<Picture N>` + 六段结构**不是同一套**。本文件记录两者关系与影响。

---

## 1. ★ 两套标签体系并存（不是新旧替代关系）

| 体系 | 谁在用 | 长相 | 例 |
|---|---|---|---|
| **vpipe 原生** | vpipe 自己的示例流水线 | `@Image1` / `@Image2` / `@Video1` | `docs/pipelines/pika-h3-flex-reference-to-video.vpipeline` |
| **MiniMax 官方** | H3 官方文档与官方提示词技能 | `<Picture N>` / `<Video N>` / `<Audio N>` | `docs/MINIMAX-H3.md` 第 1145 行等 20 处 |

**实测数据**（本地源码树 `vpipe-lab/repo/vpipe`，2026-11-18）：

| 模式 | 命中文件数 |
|---|---:|
| `@Image1` | **1**（仅 `docs/pipelines/pika-h3-flex-reference-to-video.vpipeline`） |
| `<Picture 1>` | **20** |
| `<Audio 1>` | 31 |
| `<Video 1>` | 41 |

- ⇒ **vpipe 的文档主体已经用官方 `<Picture N>` 体系**，
  只有那一个 Pika 示例流水线还写 `@ImageN`。
- ⇒ **本实验室的 P13/P13b/P18 静态夹具用的 `@Image1`**，严格说是**沿用了那一个旧示例**，
  不是官方推荐写法。**登记为待验证项 P27-b**（见 §5）。

---

## 2. 官方 Ref2VA 六段结构

官方 `h3-prompt-writing` 技能规定：full-reference（Ref2VA）改写输出**恰好六段，顺序固定**：

| 顺序 | 段名 | 作用 |
|---|---|---|
| 1 | `subject_definitions` | 定义被引用的内容与它的标签 |
| 2 | `summary` | 任务类型、目标视频、主要引用关系 |
| 3 | `retention_analysis` | 每个被引用项出现在哪、是完全保留/部分保留/迁移/复用 |
| 4 | `detailed_description` | 视觉、动作、镜头、声音、台词（按播放顺序） |
| 5 | `overall_soundscape` | 环境声与物理音 |
| 6 | `non_diegetic_music` | 只有观众能听到的背景音乐 |

Base 模式（T2VA / I2VA / FL2VA / L2VA）则用**三段**：
`integrated_multimodal_description` / `overall_soundscape` / `non_diegetic_music`。

官方输出规则（要点）：
- 改写段落**一律用英文**；只保留对话、歌词、画面里可见文字的**原语言**；
- 每个镜头写清：构图 / 主体 / 环境 / 动作 / 镜头运动 / 声音 / **被引用内容在哪个确切时间点出现**；
- **不要写剧情摘要**，不要留悬空标签，时间轴要与要求时长一致；
- 时长必须对上（4–15 秒）。

来源：<https://raw.githubusercontent.com/tgo-app-dev/valtz/main/3rd-party/minimax-h3/skills/h3-prompt-writing/SKILL.md>
与同目录 `references/base-en.txt` / `references/ref-en.txt`（MPL-2.0 随 valtz 分发）。

---

## 3. 四种标签的语义（官方定义）

| 标签 | 含义 | 什么时候单独开一条 |
|---|---|---|
| `<Subject N>` | 从参考素材里抽象出来、**可复用可改造**的可见内容（人、动物、物体、场景、服装、道具、风格、动作、表情） | 总是 |
| `<Picture N>` | 参考图本身，作为某个镜头的**首帧/关键帧/尾帧/构图锚点** | 仅当它确实充当锚点 |
| `<Video N>` | 参考视频，作为**剪辑源、续接起点、或整段时序结构来源** | 仅当它提供整段关系 |
| `<Audio N>` | 被复制或引用的音频信号 | 总是 |

- 一张图如果只用来定义人物/场景/服装/风格 → **不要**单开 `<Picture N>` 条目，
  应在对应的 `<Subject N>` 定义里引用它。
- 一个 `<Subject N>` 可以来自多个素材；一个素材也可以提供多个 subject。
- 官方例子：
  ```
  <Subject 1> is the young woman in <Picture 1>, with long dark hair, a blue cardigan, and a thin silver necklace.
  <Subject 1> is the woman whose appearance comes from <Picture 1> and whose walking motion comes from <Video 1>.
  <Picture 2> is the first frame of [Shot 1], showing a woman seated beside a café window.
  <Video 1> is the source video for the target video edit.
  ```

---

## 4. ★★★ 标签写错 **完全静默**（本轮新增的坑）

上游 `docs/MINIMAX-H3.md` 原文（本地 build `33cda00` 第 1140 行附近）：

> The number in a tag counts within its KIND, not across the list.
> Each of `<Picture i>`, `<Video k>` and `<Audio j>` has a counter of its own,
> so the third reference overall can perfectly well be `<Audio 1>` — it is the first
> *soundtrack*, whatever sits ahead of it.
> …
> **Getting this backwards writes a prompt that points at a reference which is not there,
> and nothing reports it: an unmatched tag is ordinary text to the model.**

要点拆解：

1. **计数器按类型分开**（`<Picture i>` / `<Video k>` / `<Audio j>` 各从 1 起算）。
   → 三张图 + 一段视频 + 一条音频的顺序里，第 3 个参考**完全可能是 `<Audio 1>`**。
2. ★ **未匹配的标签 = 普通文本**：模型不会报错，stage 不会 warn，
   只会把这段标签当成普通英文读进去 → **参考条件静默失效**。
3. 官方推荐顺序是「所有参考块按列表顺序先出，提示词正文在后」：
   ```
   <Picture 1>: … <Picture 2>: … <Audio 1>: … <your prompt text>
   ```
   正文里在哪儿提标签都自由（标签是回指前面已经读过的块）。

### 与本实验室既有坑的同族关系

| 坑 | 表现 | 是否静默 |
|---|---|---|
| shift 写错 | 采样器照跑，场景变了 | **是** |
| `autotune` 竞速 | 同 seed 两次不一样（★ 非唯一来源，本机竞速开也可能逐位同；须每轮现场量噪声底，见 `judgment-criteria.md` J3） | **是** |
| 旧 build 丢新字段 | 零报错零日志，输出逐位相同 | **是** |
| ★ **参考标签写错** | 零报错零告警，参考条件失效 | **是** |

⇒ **凡是「引用了但模型没吃进去」的现象，先怀疑标签，再怀疑模型。**

---

## 5. 待验证（已登记进计划表）

- **P27-b · 提示词结构对纹理沸腾绝对水平的影响**
  - 假设：静态夹具若改用官方 `<Picture 1>` 标签 + 六段结构，
    HF jitter 的**绝对值**可能低于当前的 `@Image1` 简写版。
  - **注意**：这**不影响** P18 / P13b 的**内部对照结论**（两臂用同一份提示词，
    差异只可能来自被测变量）。
  - 只影响：① 绝对值能否与上游 #55 的 0.0502 直接比；② 本实验室夹具的「代表性」。
  - 成本：2 臂 × 22 帧 ≈ 8 分钟（模型全在本地）。

---

## 6. 来源清单

| # | 来源 | 日期 | 一句话 |
|---|---|---|---|
| 1 | `valtz` 仓库 `3rd-party/minimax-h3/skills/h3-prompt-writing/SKILL.md` | 2026-11-16 推送 | 官方提示词技能的入口与五种模式 |
| 2 | 同目录 `references/ref-en.txt` | 2026-11-16 | Ref2VA 六段结构与四种标签的完整定义 |
| 3 | 同目录 `references/base-en.txt` | 2026-11-16 | T2VA/I2VA/FL2VA/L2VA 的三段结构 |
| 4 | vpipe `docs/MINIMAX-H3.md`（本地 `33cda00`，第 1140–1160 行） | 2026-11-16 | 「计数器按类型分开」+「未匹配标签是普通文本」原文 |
| 5 | vpipe `docs/pipelines/pika-h3-flex-reference-to-video.vpipeline` | — | 唯一还用 `@ImageN` 的官方示例 |


## R119 · 2026-12-31 `<d>` 对白语法是语义语音的唯一正解（K902 / K904，P219 结案）

- **来源**：MiniMax 官方 `VIDEO_PROMPT_WRITING_GUIDE_base_en.md` §4.4（2026-12-31 实读）；`https://docs.comfy.org/tutorials/video/minimax/minimax-h3-prompt-guide`（2026-12-17 更新）；`https://hellogen.ai/zh-cn/blog/minimax-h3-gibberish-speech-fix`（2026-10-09，Whisper 对照实测）；本机 R119 两臂实跑。
- **语法**：正文英文三段式 `integrated_multimodal_description` / `overall_soundscape` / `non_diegetic_music`。说话人身份+声音特征+编号 `(S1)`（多人同说 `(S1,S2)`）+动词 `says:` 全写在 `<d>` **外**；`<d>` **内**只放语言标签与逐字台词，如 `(S1) says: <d>[English] I just got this mug, and I love it.</d>`。标点保留 `, . ? !`、以单一句末标点收尾、`</d>` 后不得再接任何说明文字（会被当台词念出来）；画外音固定 `says in an off-screen voiceover` 并注明嘴唇闭合；台词比片长太短时模型会自行编话填满，须写够台词或写明静默段与完整环境音。
- **本机定量判决（P219，864×480/124f/4步/seed 6/`autotune:false`/pruned int8_convrot DiT，仅提示词对白写法不同）**：A 臂 `<d>` 标记 → ASR 逐字命中 `I just got this mug.` + `And I love it.`（mean −28.5 dB / max −8.9 dB）；B 臂叙述版「she says that she just got this mug and that she loves it」→ ASR 幻听 `As she takes, I need exercise and she loves him.`（mean −53.9 dB / max −28.0 dB，低 25.4 dB）。**⇒ 语音验收必须用 PCM + ASR 逐句比对；不要再用叙述式台词描述**。证据 `report/snapshots/r119/p219-verdict.json`、`deliverables/r119/p219-{A,B}-contact-sheet.png`。


## R120 · 2026-12-31 中文台词与 2-step 调度参数冲突（K915，二手待复现）

- **中文台词写法**：中文社区 pi-H3 1.5 两步工作流（微信公众号「秋叶Ai教程 / comfyui大本营」，2026-12-31 检索）把中文对白写为 `says softly: [Chinese] 跟你分手以后，我一直挺后悔的。`，与 K904 的 `<d>[English] …</d>` 语言标签方向一致；**是否需同样包 `<d>…</d>` 尚无本机 ASR 验证，列入 P219 延伸**。
- **★ 参数冲突（待复现）**：该社区教程给 2-step DWD `pi-Flow Scheduler` 为 `min_raw_t=0.000`、`max_raw_t=0.930`、`final_step_size_scale=0.60`，而 K891 引用的官方 `Lakonik/pi-H3` ModelScope 卡写 2/4 步统一 `max_raw_t=1.0` + `final_step_size_scale=0.5`。**以官方卡为准**，社区值疑为 pi-Flow 1.0 旧调度混用，不得直接采信；本机 P218 延伸若测 2-step 须先以官方值对照。

## R121 · 2026-12-31 中文对白三套写法冲突（K922 / K924，二手待复现）

- **三套并存约定**：① 官方 K904 `<d>[English] 逐字台词</d>`（说话人声音/身份/`(S1)`/`says:` 全在 `<d>` 外）；② HelloGen（2026-09-11，中文 640×384/124f/12 步固定 seed Whisper 对照）实测 `(S1) says: [中文] 我刚收到这个杯子，真的太喜欢了。`（**无 `<d>`**）逐字命中，叙述版把「杯子」误识为「衣服」；③ GitHub `drama-skills` / `Wanfeng1028/muse` 中文方言规定 `<d>[Chinese] 逐字台词</d>`，H3 结构字段用英文但中文对白不翻译。
- **⇒ 本机 P219 延伸须做 ASR A/B**：`<d>[Chinese] …</d>` vs `[中文] …`（无 `<d>`）vs 叙述版，不得只凭社区结论选一套；中文台词语言标签 `[Chinese]` 与 `[中文]` 的等价性同样待验。
- **口型绑定与语速（二手待复现）**：`drama-skills` 实测远处小孩喊话 + 近处骑手正脸时 3 次中 2 次口型落到骑手；显式写「The messenger does not speak; his lips remain completely closed.」并交代音色后 3/3 命中。H3 无独立 `speech_rate` 参数，也无可靠「中文每秒几字」公式，台词时长只能靠提示词指导并在生成后 ASR/口型复核。
- 来源：`https://hellogen.ai/zh-cn/blog/minimax-h3-gibberish-speech-fix`、`https://github.com/GC1368/drama-skills/blob/main/skills/short-drama-video-prompts/references/minimax-h3.md`（2026-12-31 实读）。

## R122 · 2027-01-02 中文对白验收工程闭环与官方语言清单（K930–K932、K934；社区二手待复现）

- **中文生成 + 自动 ASR 质检闭环（K930）**：`https://github.com/Xiafan828/ai-video-pipeline`（RTX 5070 Ti 16 GB / 31 GB RAM，ComfyUI + T8 插件，`minimax_h3_ref2va_pruned_int8_convrot`）确认 `<d>` 标签让 H3 联合生成音画、口型天然对齐；长片分段**禁止「上一段末帧」硬链**（20 段后亮度 147→48、脸型崩坏），须同时约束「上一段末帧 + 原始参考图」；每段生成后 faster-whisper CPU int8 转写并做**拼音级相似度 ≥0.85** 比对（字符级会被繁体/同音错字误判），<0.85 换 seed 重跑，3 次仍失败降级记录；经验语速 10.8 s ≈ 40 汉字；已知限制：唱歌高音区口型松、间奏偶发念水印语音（「字幕by…」）、无独立语速参数。
- **中文对白 CER 与口型稳定性（K931）**：Atlas Cloud 2026-08-21 五场景实测总体中文对白准确率 ~83%；标准正面叙述 sub-frame <2 帧口型延迟，快语速街谈尾音节截断、多音字/术语 lip-sync 触发不稳、动态范围场景跳切丢环境声。`mendaoai.com` 2026-12-24 汇总 15 道口播题：Pika H3 Flex 9 过/4 部分/2 败 vs H3 10/4/1；日语台词逗号 1→4 个使语速由 9.7 降到 6.4 假名/秒。异机数据，仅作提示词调优线索。
- **ASR 校验与精确裁切节点（K932）**：RunComfy `comfyui-minimax-h3-audio-T8` 的 `MiniMaxH3SpeechVerifyT8`（扩展更新 2026-12-21，1.3k stars）提供 `verify_mode=off|verify_only|trim_exact_target`，后者仅当完整目标台词按序命中才裁掉 Ref2VA 前导；`language` 11 选含 Chinese，`min_similarity` 默认 0.85（与 K930 的 0.85 阈值形成社区交叉印证）。
- **官方对白语言与 `<d>` 来源（K934）**：`https://www.minimax.io/news/minimax-h3-open-source` 明确 H3 稳定支持 11 种对白语言（Arabic、Chinese、English、French、German、Italian、Japanese、Korean、Portuguese、Russian、Spanish），输出 4–15 s / 24 fps / 32 kHz stereo；Qwen3-VL-32B tokenizer 中新增 `<d>` 特殊标记。⇒ 中文台词理应走与英文同一套 `<d>` 原生通路，是否必须 `<d>` 由本轮 P219 延伸 ASR A/B 裁决。

## R122 · 2027-01-02 P219 延伸结案：K922 中文写法冲突裁决（K935）

- **三臂同 seed 6 实跑**（864×480/124f/4 步/`autotune:false`/pruned int8_convrot DiT + released VAE，仅改 `text-prompt`）：
  - A `(S1) says: <d>[Chinese] 我刚收到这个杯子，真的太喜欢了。</d> She takes a slow sip...` → 211 s，mean −26.3 dB，ASR `那我刚收到这个杯子，真的太喜欢了。`（目标 16/17，开头多「那」1 字；`</d>` 后英文动作描述未被念出，再印证 K904）。
  - B `(S1) says: [中文] 我刚收到这个杯子，真的太喜欢了。 She takes a slow sip...`（**无 `<d>`**）→ 218 s，mean −22.0 dB，**ASR `我刚收到这个杯子，真的太喜欢了。` 逐字命中 16/16（CER 0）**。
  - C 英文叙述版（无 `<d>`）→ 219 s，mean −42.5 dB，ASR `And she J. Vz because there guess is say she really loves it.`（复现 K894/K902 babble）。
- **裁决 K922**：中文对白**非必须 `<d>`**，`[中文]` 无 `<d>` 与 `<d>[Chinese]` 均可产出目标语义台词，本 seed 下 HelloGen 的无 `<d>` 写法最干净；**英文叙述版仍必须避免**（即便英文也须 `<d>`，K902）。**局限**：A/B 同时改了 `<d>` 与 `[Chinese]`/`[中文]`，语言标签等价性未隔离；单 seed 不得外推为普适最优（SOP 10.1 / K929），R123 需单变量补测。
- 证据：`report/snapshots/r122/p219ext-verdict.json`、`deliverables/r122/p219ext-contact-sheet.png`、`logs/r122/p219ext-*.log`。
